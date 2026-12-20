import importlib.util
import math
import os
import re
import subprocess
import sys

# 起動に必要なパッケージ（import 名: pip でのパッケージ名）。requirements.txt と内容をそろえる
# tabulate は import しないが、to_markdown() が内部で使うため含める
REQUIRED_PACKAGES = {
    'googleapiclient': 'google-api-python-client',
    'pandas': 'pandas',
    'dotenv': 'python-dotenv',
    'tabulate': 'tabulate',
}

def find_missing_packages():
    """
    必要なパッケージのうち、実行中の Python に入っていないものを、pip でのパッケージ名で返す
    """
    return [package for module, package in REQUIRED_PACKAGES.items() if importlib.util.find_spec(module) is None]

# サードパーティの import より先に確認する。import で失敗すると、ダブルクリックで開いた
# ウィンドウが、エラーを読む間もなく閉じてしまうため
if __name__ == "__main__":
    missing_packages = find_missing_packages()
    if missing_packages:
        # Python が複数あるPCでも正しい方に入るように、実行中の Python を指定したコマンドを示す
        requirements_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'requirements.txt')
        install_command = subprocess.list2cmdline([sys.executable, '-m', 'pip', 'install', '-r', requirements_path])
        print("エラー: 必要なパッケージが入っていないため、起動できません。")
        print(f"不足しているパッケージ: {', '.join(missing_packages)}")
        print("コマンドプロンプト（またはターミナル）で次のコマンドを実行してから、起動し直してください。")
        print(f"\n{install_command}\n")
        input("終了するにはEnterキーを押してください...")
        sys.exit(1)

import pandas as pd  # 【修正】これが抜けていました
from dotenv import load_dotenv
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# ==========================================
# 設定: YouTube Data APIキーは、環境変数 YOUTUBE_API_KEY か、このファイルと同じフォルダの .env から読み込む
# 両方ある場合は環境変数を優先する。utf-8-sig は、BOM付きで保存された .env も読めるようにするため
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env'), encoding='utf-8-sig')
API_KEY = os.environ.get('YOUTUBE_API_KEY', '').strip()
# ==========================================

def search_youtube_videos(keyword, threshold):
    """
    YouTubeでキーワード検索を行い、ページ送りをしながら多くの動画を取得し、
    指定された再生回数以上の動画を抽出して表形式で出力する
    """
    if API_KEY in ('', 'YOUR_API_KEY'):
        print("エラー: APIキーが設定されていません。")
        print(".env.example を .env という名前でコピーし、YOUTUBE_API_KEY にご自身のキーを記入してから、起動し直してください。")
        return

    youtube = build('youtube', 'v3', developerKey=API_KEY)

    # 検索する最大件数
    MAX_SEARCH_LIMIT = 200

    print(f"\n--- '{keyword}' を検索中（上位{MAX_SEARCH_LIMIT}件をスキャン）... ---")

    try:
        video_ids = []
        next_page_token = None

        # 1. 検索ループ（ページ送り処理）
        while len(video_ids) < MAX_SEARCH_LIMIT:
            request = youtube.search().list(
                q=keyword,
                part='id',
                type='video',
                maxResults=50,
                order='viewCount',
                pageToken=next_page_token
            )
            response = request.execute()

            for item in response.get('items', []):
                if 'id' in item and 'videoId' in item['id']:
                    video_ids.append(item['id']['videoId'])

            next_page_token = response.get('nextPageToken')
            if not next_page_token:
                break

        if not video_ids:
            print("動画が見つかりませんでした。")
            return

        print(f" -> {len(video_ids)} 件の動画IDを取得しました。詳細情報を取得します...")

        # 2. 動画詳細情報の取得
        video_data = []
        chunk_size = 50
        
        for i in range(0, len(video_ids), chunk_size):
            chunk_ids = video_ids[i:i + chunk_size]

            # 【修正】インデントを修正しました
            videos_response = youtube.videos().list(
                id=','.join(chunk_ids),
                part='snippet,statistics,contentDetails'
            ).execute()

            # 3. データの抽出とフィルタリング
            for item in videos_response.get('items', []):
                stats = item.get('statistics', {})
                snippet = item.get('snippet', {})
                content_details = item.get('contentDetails', {})

                view_count = int(stats.get('viewCount', 0))

                # 【条件】指定された閾値以上
                if view_count >= threshold:
                    duration_iso = content_details.get('duration', '')
                    duration_str = "不明"
                    
                    match = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', duration_iso)
                    if match:
                        h = int(match.group(1) or 0)
                        m = int(match.group(2) or 0)
                        s = int(match.group(3) or 0)
                        total_minutes = h * 60 + m
                        duration_str = f"{total_minutes}分{s}秒"

                    video_info = {
                        # 【修正】表崩れを防ぐため、タイトルから「|」を削除
                        'タイトル': snippet.get('title', '').replace('|', ''),
                        'URL': f"https://www.youtube.com/watch?v={item['id']}",
                        '再生回数': view_count,
                        '動画投稿日': snippet.get('publishedAt', '')[:10],
                        'アカウント': snippet.get('channelTitle'),
                        '時間': duration_str
                    }
                    video_data.append(video_info)

        # 4. データフレームの作成と整形
        if not video_data:
            print(f"取得した動画の中に、{threshold:,}回再生以上の動画はありませんでした。")
            return

        df = pd.DataFrame(video_data)
        df = df.drop_duplicates(subset=['URL'])
        df = df.sort_values(by='再生回数', ascending=False)
        df['再生回数'] = df['再生回数'].apply(lambda x: f"{x:,}")

        print("\n=== 検索結果 ===")
        print(df.to_markdown(index=False))
        print("================\n")

    except HttpError as e:
        # e をそのまま表示すると、APIキーを含むリクエストURLが出てしまう
        print(f"APIエラーが発生しました: HTTP {e.status_code} {e.reason}")
    except Exception as e:
        print(f"予期せぬエラー: {e}")

if __name__ == "__main__":
    print("YouTube検索アプリを起動します。")

    while True:
        try:
            user_keyword = input("検索キーワードを入力してください (終了するには 'q' を入力): ")

            if user_keyword.lower() in ['q', 'quit', 'exit']:
                print("アプリを終了します。")
                break

            # 【修正】インデントを修正しました
            if not user_keyword.strip():
                continue

            # 再生回数の基準を選択させるループ
            threshold = 10000000 # デフォルト
            while True:
                choice = input("基準となる再生回数を選択して下さい(A=1000万､B=1億): ").strip().upper()
                if choice == 'A':
                    threshold = 8000000
                    break
                elif choice == 'B':
                    threshold = 80000000
                    break
                else:
                    print("A または B を入力してください。")

            search_youtube_videos(user_keyword, threshold)

        except KeyboardInterrupt:
            print("\nアプリを終了します。")
            break
        except Exception as e:
            print(f"エラーが発生しました: {e}")
    
    # ウィンドウがすぐ閉じないように待機
    input("終了するにはEnterキーを押してください...")