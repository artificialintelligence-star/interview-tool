from openai import OpenAI
import streamlit as st
from streamlit_js_eval import streamlit_js_eval 

st.set_page_config(page_title="Streamlit Chatbot")
st.title("Chatbot")

if "set_up_complete" not in st.session_state:
    st.session_state.set_up_complete=False
if "user_message_count" not in st.session_state:
    st.session_state.user_message_count=False
if "feedback_shown" not in st.session_state:
    st.session_state.feedback_shown=False
if "chatbot_complete" not in st.session_state:
    st.session_state.chatbot_complete=False
if "messages" not in st.session_state:
    st.session_state.message=False

def complete_setup():
    st.session_state.set_up_complete=True

def show_feedback():
    st.session_state.feedback_shown=True    

if not st.session_state.set_up_complete :   

    st.subheader('Personal Information',divider='rainbow')

    if "name" not in st.session_state:
        st.session_state["name"]=""
    if "experience" not in st.session_state:
        st.session_state["experience"]=""
    if "skills" not in st.session_state:
        st.session_state["skills"]=""    
    

    st.session_state["name"]=st.text_input(label="Name",max_chars=40,value=st.session_state["name"],placeholder="Enter you name.")

    st.session_state["experience"]=st.text_area(label="Experience",value=st.session_state["experience"],height=None,max_chars=200,placeholder="Enter your experience")

    st.session_state["skills"]=st.text_area(label="Skills",value=st.session_state["skills"],height=None,max_chars=200,placeholder="List your skills")


    if "level" not in st.session_state:
        st.session_state["level"]="Junior"
    if "position" not in st.session_state:
        st.session_state["position"]="Data Scientist"
    if "company" not in st.session_state["company"]:
        st.session_state["compnay"]="Amazon" 


    st.subheader('Company and Position',divider='rainbow')

    col1,col2=st.columns(2)

    with col1:
        st.session_state["level"]=st.radio(
            "Choose Level",
            key="visibility",
            options=["Junior","Mid Level","Senior"]
        )

    with col2:
        st.session_state["position"]=st.selection(
            "Choose a Position",
            ("Data Scientist","Data Engineer","ML Engineer","BI Analyst","Financial Analyst")
    )    
        
    st.session_state["company"]=st.selection(
        "Choose a Company",
        ("Amazon","BMC","Google","Udemy","Microsoft","Meta")
    )    

    st.write(f"**Your information:{st.session_state["level"]}{st.session_state["position"]} at {st.session_state["company"]}**")

    if st.button("Start Interview", on_click=complete_setup):
        st.write("SetUp  complete. Start Interview....")


if st.session_state.setup_complete and not st.session_state.feedback_shown and not st.session_state.chat_complete: 

    st.info(
        """
        Start by introducing yourself.
        """
    )       
    client=OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

    if "openai_model" not in st.session_state:
        st.session_state["openai_model"]="gpt-4o"


    if not st.session_state.messages:
        st.session_state.messages=[{"role":"system","content":f"You are an HR executive that interviews and interviewee called {st.session_state["name"]} with experience {st.session_state["experience"]} and skills {st.session_state["skills"]}.You should interview them for the position {st.session_state["level"]} {st.session_state["position"]} at company {st.session_state["company"]}."}]

    for m in st.session_state.messages:
        if m["role"]!="system":
            with st.chat_message(m["role"]):
                st.markdown(m["content"])

    if st.session_state.user_message_count<5:
        if prompt := st.chat_input("Your answer",max_chars=1000):
            st.session_state.messages.append({"role": "user", "content": prompt})

            with st.chat_message("user"):
                st.markdown(prompt)
                
            if st.session_state.user_message_count<4:
                with st.chat_message("assistant"):
                    stream = client.chat.completions.create(
                        model=st.session_state["openai_model"],
                        messages=[
                            {"role": m["role"], "content": m["content"]}
                            for m in st.session_state.messages
                        ],
                        stream=True,
                    )    

                    response = st.write_stream(stream)

                st.session_state.messages.append({"role": "assistant", "content": response})
            st.session_state.user_message_count+=1

    if st.session_state.user_message_count>=5:
        st.session_state.chat_complete=True    

if st.session_state.chat_complate and not st.session_state.feedback_shown:
    if st.button("Get Feedback",on_click=show_feedback):
        st.write("Fetching Feedback...")

if st.session_state.feedback_shown:
    st.subheader("Feedback")

    converstaion_history="\n".join([f"{msg['role']}:{msg['content']}" for msg in st.session_state.messages])

    feedback_client=OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

    feedback_completion=feedback_client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role":"system","content":"""You are a helpful tool that provides feedback on an interview performance.
             Before the feedback, give a score of 1 to 10.
             Follow this format:
             Overall Score:
             Feedback:
             Give only the feedback do not ask any additional questions.
             """},
             {"role":"user","content":f" This is the interview you need to evaluate.You are only a tool and should not engage in converstaion:{conversation_history}"}
        ]
    )


    st.write(feedback_completion.choices[0].message.content)

    if st.button("Restart Interview",type="primary"):
        streamlit_js_eval(js_expressions="parent.window.location.reload()")
