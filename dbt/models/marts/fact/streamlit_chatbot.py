#!/usr/bin/env python
# coding: utf-8

# In[1]:


import duckdb
import ollama
import pandas as pd
import streamlit as st

from pathlib import Path


# In[2]:


db_path = Path.cwd().parent.parent.parent.parent / "data" / "die_zeit.duckdb"
con = duckdb.connect(db_path)


# In[5]:


fact_article_tokens_df = con.execute("select * from fact_article_tokens").df()


# In[10]:


fact_article_tokens_col_str = str(fact_article_tokens_df.columns.tolist()).replace("'","").replace("[","").replace("]","")


# In[12]:


st.title("💬 Die Zeit Entdecker")


# In[13]:


frage = st.text_area("Frage auf Deutsch")


# In[14]:


if st.button("Ergebnis generieren"):
    prompt = f"""
    Du bist ein SQL-Experte.

    Deine Aufgabe ist es, eine deutsche Benutzerfrage in SQL umzuwandeln.

    Regeln:
    - Gib ausschließlich SQL zuruck.
    - Keine Erklärungen.
    - Kein Markdown.
    - Gib ausschließlich reinen SQL-Code zurück, ohne Markdown oder ```sql```-Blöcke.
    - Verwende nur SELECT-Anweisungen
    - Verwende nur Tabellen und Spalten aus dem Schema.
    - Verwende DuckDB-kompatible SQL-Syntax (LIMIT statt TOP).
    - Zeige auch COUNT() wenn sinnvoll.
    - Wenn die Benutzerfrage nach 'Subjekt' oder 'Subjekte' fragt, verwende die Spalte `subject`.
    - Wenn die Benutzerfrage nach 'Verb' fragt, verwende die Spalte `verb`.
    - Wenn die Benutzerfrage nach 'Objekt' fragt, verwende die Spalte `object`.
    - Filtere nur Werte, deren erstes Zeichen ein Großbuchstabe (A–Z) ist.

    Tabellen: fact_article_tokens
    Spalten: {fact_article_tokens_col_str}

    Benutzerfrage:
    {frage}
    
    """
    try:
        response = ollama.chat(
            model="qwen2.5:3b",
            messages=[{"role": "user", "content": prompt}],
            options={
                "num_predict": 150,
                "temperature": 0,
                "seed": 42
            }
        )
    
        sql = response["message"]["content"]

        result_df = con.execute(sql).df()
    
        st.code(sql, language="sql")
        st.dataframe(result_df)
    except Exception as e:
        st.error(str(e))


# In[5]:


con.close()


# In[ ]:




