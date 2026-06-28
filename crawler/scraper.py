#!/usr/bin/env python
# coding: utf-8

# In[16]:


import dateparser
import duckdb
import os
import pandas as pd
import requests

from bs4 import BeautifulSoup
from datetime import datetime
from pathlib import Path


# In[5]:


db_path = Path.cwd().parent / "data" / "die_zeit.duckdb"
con = duckdb.connect(db_path)


# In[9]:


url_clean_list = []


# In[7]:


url_list = ['https://www.zeit.de/politik/index',
           'https://www.zeit.de/wirtschaft/index',
           'https://www.zeit.de/geld/index',
           'https://www.zeit.de/gesellschaft/index',
           'https://www.zeit.de/feuilleton/index',
           'https://www.zeit.de/politisches-feuilleton/index',
           'https://www.zeit.de/gesundheit/index',
           'https://www.zeit.de/familie/index',
           'https://www.zeit.de/entdecken/index',
           'https://www.zeit.de/sinn/index',
           'https://www.zeit.de/sport/index',
           'https://www.zeit.de/schweiz/index',
           'https://www.zeit.de/zeit-magazin/index',
           'https://www.zeit.de/zeit-magazin/wochenmarkt/index',
           'https://www.zeit.de/wochenende/index',
           'https://www.zeit.de/arbeit/index',
           'https://www.zeit.de/wissenschaft/index',
           'https://www.zeit.de/bildung/index',
           'https://www.zeit.de/campus/index',
           'https://www.zeit.de/digital/index',
           'https://www.zeit.de/mobilitaet/index',
           'https://www.zeit.de/hamburg/index',
           'https://www.zeit.de/oesterreich/index']


# In[11]:


# Scraping Die Zeit pages
for url in url_list:
    print(url)
    html = requests.get(url).text
    soup = BeautifulSoup(html, "html.parser")
    
    articles = soup.select("article a")
    
    # clean url list get article only URL
    for a in articles:
        link = a.get("href")

        if (link.startswith('https://www.zeit.de') 
            and '#' not in link 
            and '?' not in link
            and str(datetime.now().year) in link):
            
            url_map = {}
            url_map['link'] = link
            url_map['category'] = url.replace('https://www.zeit.de/', '').replace('/index', '')
            url_clean_list.append(url_map)


# In[13]:


len(url_clean_list)


# In[19]:


url_clean_df = pd.DataFrame(url_clean_list).drop_duplicates()


# In[32]:


url_clean_list = url_clean_df.to_dict(orient="records")


# In[22]:


# con.execute("""
#     CREATE SEQUENCE seq_staging_article_id START 1;
#     """)


# In[23]:


con.execute("""
CREATE OR REPLACE TABLE staging_articles (
    id INTEGER PRIMARY KEY DEFAULT nextval('seq_staging_article_id'),
    title TEXT,
    url TEXT,
    category TEXT,
    published_at TIMESTAMP,
    summary TEXT,
    content TEXT,
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
""")


# In[34]:


count = 0
for item in url_clean_list:
    url = item['link']
    article_category = item['category']
    article_html = requests.get(url).text
    article_soup = BeautifulSoup(article_html, "html.parser")
    
    try:
        article_title = article_soup.select("h1.article-heading")[0].text
    except IndexError:
        try:
            article_title = article_soup.select("span.headline__title")[0].text
        except IndexError:
            article_title = url.split('/')[-1].replace('-', ' ').title()
    article_title = article_title.replace('Z+ (abopflichtiger Inhalt);', '').strip()
    try:
        published_time = article_soup.select(".metadata__date")[0].text.strip()
    except IndexError:
        try:
            published_time = article_soup.select("time.meta__date")[0].text.strip()
        except IndexError:
            published_time = None
    finally:
        if(published_time is not None):
            published_time = published_time.replace("Aktualisiert am ", "")
            published_time = dateparser.parse(published_time, languages=['de'])
    
    try:
        article_summary = article_soup.select("div.summary")[0].text.strip()
    except IndexError:
        try:
            article_summary = article_soup.select("div.header-article__subtitle")[0].text.strip()
        except IndexError:
            article_summary = None
            
    paragraphs = article_soup.select("p.paragraph")
    article_content = " ".join([p.get_text() for p in paragraphs])
    
    if(published_time is not None):
        con.execute("""
            INSERT INTO staging_articles (title, url, category, published_at, summary, content)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [article_title, url, article_category, published_time, article_summary, article_content])
    print(count)
    count+=1


# In[35]:


staging_articles_df = con.execute("SELECT * FROM staging_articles").df()


# In[36]:


staging_articles_df


# In[187]:


con.close()


# In[ ]:




