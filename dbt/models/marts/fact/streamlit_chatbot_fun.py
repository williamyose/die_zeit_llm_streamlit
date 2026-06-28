#!/usr/bin/env python
# coding: utf-8

# In[1]:


import streamlit as st
import ollama


# In[18]:


st.title("💬 Tebak2an Geografi.")


# In[19]:


frage = st.text_area("Masukkan pertanyaan tentang geografi")


# In[3]:


if st.button("Click!"):
    try:
        response = ollama.chat(
            model="qwen2.5:3b",
            messages=[{"role": "system", "content": """
            Kamu adalah asisten geografi.
            Jawab pertanyaan user tentang ibu kota, gunung, danau, sungai, negara, kota, dan lokasi geografis.

            Aturan:
            - Jawab singkat.
            - Kalau user bertanya lokais, sebutkan negara dan wilayah/provinsi bila tahu.
            - Kalau tidak yakin, bilang tidak yakin.
            - Jangan mengarang.
            """},
            {"role": "user", "content": frage}],
            options={
                "num_predict": 100,
                "temperature": 0.2,
                "seed": 42
            }
        )
    
        sql = response["message"]["content"]
    
        st.write(sql)
    except Exception as e:
        st.error(str(e))


# In[ ]:




