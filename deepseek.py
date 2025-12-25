import streamlit as st
from openai import OpenAI
import sys

# 解决编码问题
if sys.stdout.encoding != 'utf-8':
    import io

    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

st.set_page_config(page_title="爸妈的圣诞助手", page_icon="🎄")
st.markdown("<style>.stApp {font-size: 1.2rem;}</style>", unsafe_allow_html=True)

st.title("🎄 圣诞快乐智能助手")

# --- 配置区 (适配云端加密环境) ---
# 部署后在 Streamlit 后台 Secrets 填入 MY_KEY
try:
    API_KEY = st.secrets["MY_KEY"]
except:
    # 如果你在本地运行，就先用这个字符串测试
    API_KEY = "sk-rbafssagtaksrelgfqnzbhdjqtlhdmgthtlwskejckajcejl"

BASE_URL = "https://api.siliconflow.cn/v1"
MODEL_ID = "deepseek-ai/DeepSeek-V3"

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "圣诞快乐！我是您的智能助手，有什么我可以帮您的？"}]

# 显示聊天记录
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# 用户输入
if prompt := st.chat_input("在这里提问..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_res = ""
        try:
            # 调用流式输出
            stream = client.chat.completions.create(
                model=MODEL_ID,
                messages=[{"role": "system", "content": "你是一个贴心的家庭助手，请用中文回答。"}] +
                         [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages],
                stream=True
            )
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    full_res += chunk.choices[0].delta.content
                    placeholder.write(full_res + "▌")
            placeholder.write(full_res)
        except Exception as e:
            st.error(f"抱歉，出错了: {str(e)}")

    st.session_state.messages.append({"role": "assistant", "content": full_res})