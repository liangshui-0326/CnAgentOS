# 瞭望采集引擎 - 动态解析与采集（纯标准库实现）

import json
import re
import urllib.parse
import urllib.request
import ssl
from html.parser import HTMLParser


class SimpleHTMLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.results = []
        self.current_tag = None
        self.current_attrs = []
        self.current_text = ""
        self.in_target = False
        self.target_tags = set()
        self.target_attrs = {}
        self.depth = 0
        self.target_depth = 0

    def reset_state(self):
        self.results = []
        self.current_tag = None
        self.current_attrs = []
        self.current_text = ""
        self.in_target = False
        self.depth = 0
        self.target_depth = 0


class LinkExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.current_tag = None
        self.current_attrs = {}
        self.current_text = ""
        self.in_link = False

    def handle_starttag(self, tag, attrs):
        self.current_tag = tag
        self.current_attrs = dict(attrs)
        self.current_text = ""
        if tag == 'a' and 'href' in self.current_attrs:
            self.in_link = True

    def handle_endtag(self, tag):
        if self.in_link and tag == 'a':
            self.links.append({
                'text': self.current_text.strip(),
                'href': self.current_attrs.get('href', '')
            })
            self.in_link = False
        self.current_tag = None
        self.current_attrs = {}

    def handle_data(self, data):
        if self.in_link:
            self.current_text += data


class WatchCollector:
    @staticmethod
    def build_url(source, keyword, page_num=0):
        base_url = source["base_url"].rstrip("/")
        url_template = source["url_template"]
        params_config = json.loads(source["params_config"]) if source["params_config"] else {}
        
        params = {}
        for key, value in params_config.items():
            if "{keyword}" in str(value):
                params[key] = keyword
            elif "{page}" in str(value):
                page_step = page_num * 10
                params[key] = str(value).replace("{page}", str(page_step))
            else:
                params[key] = value
        
        query_string = urllib.parse.urlencode(params)
        full_url = f"{base_url}{url_template}?{query_string}"
        return full_url

    @staticmethod
    def fetch_html(url, headers_config):
        headers = json.loads(headers_config) if headers_config else {}
        req = urllib.request.Request(url)
        for key, value in headers.items():
            req.add_header(key, value)
        
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        
        try:
            with urllib.request.urlopen(req, timeout=30, context=context) as response:
                html = response.read()
                try:
                    return html.decode("utf-8")
                except UnicodeDecodeError:
                    return html.decode("gbk", errors="ignore")
        except Exception as e:
            return None

    @staticmethod
    def parse_items(html, source):
        if not html:
            return []
        
        field_rules = json.loads(source["field_rules"]) if source["field_rules"] else {}
        
        items = []
        links = []
        
        parser = LinkExtractor()
        try:
            parser.feed(html)
            links = parser.links
        except Exception:
            pass
        
        for link in links:
            if link['text'] and len(link['text']) > 5:
                item = {
                    'title': link['text'],
                    'url': link['href'] if link['href'].startswith('http') else source['base_url'] + link['href'] if link['href'].startswith('/') else link['href'],
                    'author': '',
                    'time': '',
                    'content': '',
                    'summary': ''
                }
                items.append(item)
        
        return items

    @staticmethod
    def collect(source, keyword, pages=1, per_page=10):
        all_items = []
        for page in range(pages):
            url = WatchCollector.build_url(source, keyword, page)
            html = WatchCollector.fetch_html(url, source["headers_config"])
            if html:
                items = WatchCollector.parse_items(html, source)
                all_items.extend(items)
        return all_items
