import os
import streamlit as st
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage, AIMessage

# APIキー読み込み
load_dotenv()  # .env から読み込み
try:
    if "OPENAI_API_KEY" in st.secrets:  
        os.environ["OPENAI_API_KEY"] = st.secrets["OPENAI_API_KEY"]
except Exception:
    # ローカルなど secrets 未設定時はスルー
    pass

# 画面設定
st.set_page_config(page_title="LLM App")
st.title("LLM APP")
st.write("""
1つの入力フォームの内容を **LangChain** で **OpenAI LLM** に渡して、回答を表示します。  
**ラジオボタン**で専門家ロール（振る舞い）を切り替えられます。
""")

# ロール選択
role = st.radio(
    "専門家ロールを選択してください。",
    ["キャリア相談", "データ分析"]
)

# ロールに応じたシステムメッセージ
SYSTEM_PROMPTS = {
    "キャリア相談": "あなたはキャリア相談の専門家です。やさしく、具体例を交えて日本語で助言してください。",
    "データ分析": "あなたはデータ分析の専門家です。仮説・検証手順を簡潔に日本語で提案してください。"
}

# 入力フォーム
user_text = st.text_input(
    "質問・相談内容を入力して「実行」を押してください。",
    placeholder="例：自己PRの伝え方を教えてください"
)

# LLM呼び出し関数
def run_llm(input_text: str, selected_role: str) -> str:
    if not os.environ.get("OPENAI_API_KEY"):
        return "エラー: OPENAI_API_KEY が設定されていません（.env または Secrets を確認）。"

    sys_msg = SystemMessage(content=SYSTEM_PROMPTS.get(selected_role, "You are a helpful assistant."))
    msgs = [sys_msg]

    # ユーザーの相談を最後に追加
    msgs.append(HumanMessage(content=input_text))

    try:
        llm = ChatOpenAI(model_name="gpt-4o-mini", temperature=0)
        result = llm(msgs) 
        return result.content.strip()
    except Exception as e:
        return f"LLM呼び出しエラー: {e}"

# 実行ボタン
if st.button("実行"):
    if not user_text.strip():
        st.error("テキストを入力してから「実行」を押してください。")
    else:
        with st.spinner("LLMに問い合わせ中..."):
            answer = run_llm(user_text, role)
        st.divider()
        st.subheader("回答")
        st.write(answer)

# 操作説明
with st.expander("操作ガイド（開く）"):
    st.write("1) ロール選択  2) テキスト入力  3) 実行")