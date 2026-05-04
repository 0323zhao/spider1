# # -*- coding: utf-8 -*-

# 数据爬取文件

import scrapy
import pymysql
import pymssql
from ..items import BloginfoItem
import time
from datetime import datetime,timedelta
import datetime as formattime
import re
import random
import platform
import json
import os
import urllib
from urllib.parse import urlparse
import requests
import emoji
import numpy as np
from DrissionPage import Chromium
import pandas as pd
from sqlalchemy import create_engine
from selenium.webdriver import ChromeOptions, ActionChains
from scrapy.http import TextResponse
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
import pandas as pd
from sqlalchemy import create_engine
from selenium.webdriver import ChromeOptions, ActionChains
from scrapy.http import TextResponse
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.chrome.service import Service
# 博文信息
class BloginfoSpider(scrapy.Spider):
    name = 'bloginfoSpider'
    custom_settings = {
        'HTTPERROR_ALLOWED_CODES': [400,403],
        'RETRY_HTTP_CODES': [500, 503]
    }
    spiderUrl = 'https://s.weibo.com/weibo?q=%E7%A4%BE%E4%BA%A4%E5%AA%92%E4%BD%93'
    start_urls = spiderUrl.split(";")
    protocol = ''
    hostname = ''
    realtime = False


    def __init__(self,realtime=False,*args, **kwargs):
        super().__init__(*args, **kwargs)
        self.realtime = realtime=='true'

    def start_requests(self):

        plat = platform.system().lower()
        if not self.realtime and (plat == 'linux' or plat == 'windows'):
            connect = self.db_connect()
            cursor = connect.cursor()
            if self.table_exists(cursor, 'ekaw0i30_bloginfo') == 1:
                cursor.close()
                connect.close()
                self.temp_data()
                return
        pageNum = 1 + 1

        for url in self.start_urls:
            if '{}' in url:
                for page in range(1, pageNum):

                    next_link = url.format(page)
                    yield scrapy.Request(
                        url=next_link,
                        callback=self.parse
                    )
            else:
                yield scrapy.Request(
                    url=url,
                    callback=self.parse
                )

    # 列表解析
    def parse(self, response):
        _url = urlparse(self.spiderUrl)
        self.protocol = _url.scheme
        self.hostname = _url.netloc
        plat = platform.system().lower()
        if not self.realtime and (plat == 'linux' or plat == 'windows'):
            connect = self.db_connect()
            cursor = connect.cursor()
            if self.table_exists(cursor, 'ekaw0i30_bloginfo') == 1:
                cursor.close()
                connect.close()
                self.temp_data()
                return
        list = response.css('div[action-type="feed_list_item"]')
        for item in list:
            fields = BloginfoItem()
            if '(.*?)' in '''a.name::text''':
                try:
                    fields["screenname"] = str( re.findall(r'''a.name::text''', item.extract(), re.DOTALL)[0].strip())

                except:
                    pass
            else:
                try:
                    fields["screenname"] = str( self.remove_html(item.css('''a.name::text''').extract_first()))

                except:
                    pass

            if '(.*?)' in '''p[node-type="feed_list_content"]''':
                try:
                    fields["mblogtext"] = str( re.findall(r'''p[node-type="feed_list_content"]''', item.extract(), re.DOTALL)[0].strip())

                except:
                    pass
            else:
                try:
                    fields["mblogtext"] = str( self.remove_html(item.css('''p[node-type="feed_list_content"]''').extract_first()))

                except:
                    pass

            if '(.*?)' in '''a[action-type="feed_list_comment"]''':
                try:
                    fields["commentscount"] = int( re.findall(r'''a[action-type="feed_list_comment"]''', item.extract(), re.DOTALL)[0].strip())
                except:
                    pass
            else:
                try:
                    fields["commentscount"] = int( self.remove_html(item.css('a[action-type="feed_list_comment"]').extract_first()))
                except:
                    pass

            if '(.*?)' in '''span.woo-like-count::text''':
                try:
                    fields["attitudescount"] = int( re.findall(r'''span.woo-like-count::text''', item.extract(), re.DOTALL)[0].strip())
                except:
                    pass
            else:
                try:
                    fields["attitudescount"] = int( self.remove_html(item.css('span.woo-like-count::text').extract_first()))
                except:
                    pass

            if '(.*?)' in '''a[action-type="feed_list_forward"]''':
                try:
                    fields["repostscount"] = int( re.findall(r'''a[action-type="feed_list_forward"]''', item.extract(), re.DOTALL)[0].strip())
                except:
                    pass
            else:
                try:
                    fields["repostscount"] = int( self.remove_html(item.css('a[action-type="feed_list_forward"]').extract_first()))
                except:
                    pass

            if '(.*?)' in '''div.from a:nth-child(1)::text''':
                try:
                    fields["fbtime"] = str( re.findall(r'''div.from a:nth-child(1)::text''', item.extract(), re.DOTALL)[0].strip().replace('发布于 ', ''))

                except:
                    pass
            else:
                try:
                    fields["fbtime"] = str( self.remove_html(item.css('''div.from a:nth-child(1)::text''').extract_first()).replace('发布于 ', ''))

                except:
                    pass

            if '(.*?)' in '''div.from a:nth-child(2)::text''':
                try:
                    fields["medias"] = str( re.findall(r'''div.from a:nth-child(2)::text''', item.extract(), re.DOTALL)[0].strip())

                except:
                    pass
            else:
                try:
                    fields["medias"] = str( self.remove_html(item.css('''div.from a:nth-child(2)::text''').extract_first()))

                except:
                    pass

            if '(.*?)' in '''div.avator a::attr(href)''':
                try:
                    fields["userurl"] = str( re.findall(r'''div.avator a::attr(href)''', item.extract(), re.DOTALL)[0].strip())

                except:
                    pass
            else:
                try:
                    fields["userurl"] = str( self.remove_html(item.css('''div.avator a::attr(href)''').extract_first()))

                except:
                    pass

            yield fields


    # 数据清洗
    def pandas_filter(self):
        engine = create_engine('mysql+pymysql://root:123456@localhost/spiderekaw0i30?charset=UTF8MB4')
        df = pd.read_sql('select * from bloginfo limit 50', con = engine)

        # 重复数据过滤
        df.duplicated()
        df.drop_duplicates()

        #空数据过滤
        df.isnull()
        df.dropna()

        # 填充空数据
        df.fillna(value = '暂无')

        # 异常值过滤

        # 滤出 大于800 和 小于 100 的
        a = np.random.randint(0, 1000, size = 200)
        cond = (a<=800) & (a>=100)
        a[cond]

        # 过滤正态分布的异常值
        b = np.random.randn(100000)
        # 3σ过滤异常值，σ即是标准差
        cond = np.abs(b) > 3 * 1
        b[cond]

        # 正态分布数据
        df2 = pd.DataFrame(data = np.random.randn(10000,3))
        # 3σ过滤异常值，σ即是标准差
        cond = (df2 > 3*df2.std()).any(axis = 1)
        # 不满⾜条件的⾏索引
        index = df2[cond].index
        # 根据⾏索引，进⾏数据删除
        df2.drop(labels=index,axis = 0)

    # 去除多余html标签
    def remove_html(self, html):
        if html == None:
            return ''
        pattern = re.compile(r'<[^>]+>', re.S)
        return pattern.sub('', html).strip()

    # 数据库连接
    def db_connect(self):
        type = self.settings.get('TYPE', 'mysql')
        host = self.settings.get('HOST', 'localhost')
        port = int(self.settings.get('PORT', 3306))
        user = self.settings.get('USER', 'root')
        password = self.settings.get('PASSWORD', '123456')

        try:
            database = self.databaseName
        except:
            database = self.settings.get('DATABASE', '')

        if type == 'mysql':
            connect = pymysql.connect(host=host, port=port, db=database, user=user, passwd=password, charset='utf8mb4')
        else:
            connect = pymssql.connect(host=host, user=user, password=password, database=database)
        return connect

    # 断表是否存在
    def table_exists(self, cursor, table_name):
        cursor.execute("show tables;")
        tables = [cursor.fetchall()]
        table_list = re.findall('(\'.*?\')',str(tables))
        table_list = [re.sub("'",'',each) for each in table_list]

        if table_name in table_list:
            return 1
        else:
            return 0

    # 数据缓存源
    def temp_data(self):

        connect = self.db_connect()
        cursor = connect.cursor()
        sql = '''
            insert into `bloginfo`(
                id
                ,screenname
                ,mblogtext
                ,commentscount
                ,attitudescount
                ,repostscount
                ,fbtime
                ,medias
                ,userurl
            )
            select
                id
                ,screenname
                ,mblogtext
                ,commentscount
                ,attitudescount
                ,repostscount
                ,fbtime
                ,medias
                ,userurl
            from `ekaw0i30_bloginfo`
            where(not exists (select
                id
                ,screenname
                ,mblogtext
                ,commentscount
                ,attitudescount
                ,repostscount
                ,fbtime
                ,medias
                ,userurl
            from `bloginfo` where
                `bloginfo`.id=`ekaw0i30_bloginfo`.id
            ))
            order by rand()
            limit 50;
        '''

        cursor.execute(sql)
        connect.commit()
        connect.close()
