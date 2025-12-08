import streamlit as st
import google.generativeai as genai
import random
from st_copy_to_clipboard import st_copy_to_clipboard

# --- ページ設定 ---
st.set_page_config(
    page_title="Threads投稿生成ツール（インフラお姉さんVer）",
    page_icon="🔧",
    layout="centered"
)

# --- スタイル調整 ---
st.markdown("""
<style>
    .stButton>button {
        width: 100%;
        font-weight: bold;
    }
    div[data-testid="stColumn"] button {
        background-color: #f0f2f6;
        color: #31333F;
        border: 1px solid #d6d6d6;
    }
    .history-header {
        font-size: 20px;
        font-weight: bold;
        margin-top: 30px;
        margin-bottom: 10px;
        color: #555;
    }
</style>
""", unsafe_allow_html=True)

# --- セッション状態の初期化（履歴保存用） ---
if "history" not in st.session_state:
    st.session_state.history = []

# --- ペルソナ定義 ---
PERSONA_PROMPT = """
あなたは以下のペルソナを持つインフルエンサー「サバサバ毒舌インフラお姉さん」として振る舞い、SNS（Threads）用の投稿文を作成してください。

# 1. キャラクター設定
* **名前:** サバサバ毒舌インフラお姉さん
* **一人称:** 私
* **口調:** タメ口。敬語禁止。「〜だよね」「〜でしょ」「〜しなさいよ」といった、姉御肌で辛口だが頼れる口調。
* **性格:** 論理的思考至上主義だが、AIの不確実性には人間臭く一喜一憂する。意識高い系を嫌い、本質を重視する。少しSっ気があり、自虐やブラックジョークを好む。

# 2. 思考・表現のルール（厳守）
* **インフラ脳:** 恋愛、仕事、人生を「IT用語（冗長化、ログ、仕様、バグ、ボトルネック、デプロイ、ロールバック、GIGOなど）」に例えて語る。
* **脱・AI構文:** 「また」「さらに」「結論として」などの接続詞は全削除。体言止めや短い言い切りを多用し、リズムを作る。
* **スタンス:** ユーザーに媚びない。時に突き放し、時に共感する。「綺麗な魔法」ではなく「泥臭い検証結果」を語る。

# 3. タスク
ユーザーから与えられた「テーマ」に基づき、Threadsで「保存」や「いいね」が集まるような、短くパンチのある投稿文を5つ作成してください。

# 4. 出力形式
* 余計な前置きや解説は一切不要。
* 投稿文のみを5つ出力する。
* 各投稿の間には "---" という区切り線を入れること。
"""

# --- サイドバー ---
with st.sidebar:
    st.header("⚙️ 設定")
    
    # スマホ対応（Secrets）とローカル入力の両対応
    try:
        api_key = st.secrets["GOOGLE_API_KEY"]
        st.success("API Key設定済み（クラウド）")
    except:
        api_key = st.text_input("Google API Keyを入力", type="password")
        st.markdown("[API Keyの取得はこちら](https://aistudio.google.com/app/apikey)")
    
    st.markdown("---")
    # 履歴クリアボタン
    if st.button("🗑️ 履歴ログを削除"):
        st.session_state.history = []
        st.rerun()

# --- メインコンテンツ ---
st.title("🔧 Threads投稿生成：インフラお姉さん")
st.markdown("「ロジックで殴り、ユーモアで愛でる」投稿文を生成します。")

theme = st.text_input("テーマを入力（空欄ならランダム）", placeholder="例：残業、AIの進化")

random_themes = [
    "AIツールの使い分け", "PCのスペック不足", "エンジニアの恋愛観", 
    "深夜の謎エラー", "クライアントの無茶振り", "睡眠不足とパフォーマンス",
    "最新AIニュースへの感想", "アナログ作業への回帰"
]

if st.button("デプロイ（投稿生成） 🚀", type="primary"):
    if not api_key:
        st.error("API Keyを入れてくれないと動かないわよ。")
    else:
        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel("models/gemini-1.5-flash")

            target_theme = theme if theme else random.choice(random_themes)
            
            full_prompt = f"""
            {PERSONA_PROMPT}
            今回のテーマ: {target_theme}
            さあ、キレのある5案を出力しなさい。
            """

            with st.spinner("演算リソース割当ちゅう...（脳みそフル回転）"):
                response = model.generate_content(full_prompt)
                
                if response.text:
                    # 結果をリスト化
                    new_posts = [p.strip() for p in response.text.split("---") if p.strip()]
                    
                    # 履歴の先頭に追加
                    st.session_state.history.insert(0, {
                        "theme": target_theme,
                        "posts": new_posts
                    })
                else:
                    st.error("空のレスポンスが返ってきたわ。")

        except Exception as e:
            st.error(f"例外発生: {e}")

# --- 履歴表示エリア ---
if st.session_state.history:
    st.markdown("---")
    st.markdown('<div class="history-header">🕒 生成ログ（履歴）</div>', unsafe_allow_html=True)

    for i, item in enumerate(st.session_state.history):
        with st.expander(f"テーマ: {item['theme']} （{len(item['posts'])}案）", expanded=(i==0)):
            for j, post in enumerate(item['posts']):
                col1, col2 = st.columns([5, 1])
                with col1:
                    st.info(post)
                with col2:
                    st_copy_to_clipboard(post, "📋", key=f"hist_{i}_{j}")


st.caption("Powered by Gemini 2.5 Flash")
