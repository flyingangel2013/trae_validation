import requests
from bs4 import BeautifulSoup
import re
from typing import List, Dict, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time


def get_page_content(url: str) -> str:
    """使用Selenium获取页面内容，处理JavaScript渲染

    Args:
        url: 要获取内容的URL

    Returns:
        页面的HTML内容
    """
    # 配置Chrome选项
    chrome_options = Options()
    chrome_options.add_argument('--headless')  # 无头模式
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.7390.123 Safari/537.36')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920x1080')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_experimental_option('excludeSwitches', ['enable-automation'])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    # 初始化WebDriver
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    try:
        # 打开页面
        driver.get(url)
        
        # 打印当前URL（可能有重定向）
        print(f"当前URL: {driver.current_url}")
        
        # 等待页面加载完成
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.TAG_NAME, 'h1'))
        )
        
        # 等待一些时间以确保JavaScript完全渲染
        time.sleep(3)
        
        # 保存截图用于调试
        driver.save_screenshot('debug_screenshot.png')
        
        # 打印页面标题
        print(f"页面标题: {driver.title}")
        
        # 获取页面内容
        page_content = driver.page_source
        
        # 保存页面内容到文件用于调试
        with open('debug_selenium.html', 'w', encoding='utf-8') as f:
            f.write(page_content)
        
        return page_content
    except Exception as e:
        print(f"Selenium错误: {type(e).__name__}: {e}")
        # 保存错误信息到文件
        with open('selenium_error.log', 'w', encoding='utf-8') as f:
            f.write(f"错误类型: {type(e).__name__}\n错误信息: {e}")
        # 尝试获取当前页面内容（即使加载失败）
        try:
            error_page_content = driver.page_source
            with open('error_page.html', 'w', encoding='utf-8') as f:
                f.write(error_page_content)
        except:
            pass
        finally:
            driver.quit()
        raise

def parse_toutiao_article(url: str, html: Optional[str] = None) -> Dict[str, any]:
    """解析单个头条文章的HTML内容，提取关键信息

    Args:
        url: 头条文章的URL
        html: 可选参数，直接提供HTML内容以跳过网络请求

    Returns:
        包含文章信息的字典，键包括url、title、publish_time、author、likes、comments、favorites、shares
        如果解析失败，相关字段会包含错误信息
    """
    article_info = {
        'url': url,
        'title': '',
        'publish_time': '',
        'author': '',
        'likes': 0,
        'comments': 0,
        'favorites': 0,
        'shares': 0
    }

    try:
        # 获取页面内容（如果提供了html参数则直接使用，否则通过网络请求获取）
        if html:
            page_content = html
            print(f"使用提供的HTML内容，长度: {len(page_content)}字符")
        else:
            page_content = get_page_content(url)
            print(f"通过网络请求获取页面内容，长度: {len(page_content)}字符")
            # 保存页面内容到文件用于调试
            with open('debug_page.html', 'w', encoding='utf-8') as f:
                f.write(page_content)

        # 解析HTML内容
        soup = BeautifulSoup(page_content, 'html.parser')

        # 打印页面基本信息
        print(f"页面标题: {soup.title.string if soup.title else '无标题'}")
        print(f"h1标签数量: {len(soup.find_all('h1'))}")
        print(f"script标签数量: {len(soup.find_all('script'))}")

        # 解析标题
        title_tag = soup.find('h1')
        if title_tag:
            article_info['title'] = title_tag.get_text(strip=True)
            print(f"找到h1标题: {article_info['title']}")
        else:
            # 尝试从meta标签获取标题
            meta_title = soup.find('meta', property='og:title')
            if meta_title:
                article_info['title'] = meta_title.get('content', '').strip()
                print(f"找到meta标题: {article_info['title']}")
            else:
                article_info['title'] = '标题未找到'
                print("未找到标题")

        # 解析发布时间
        time_tag = soup.find('meta', itemprop='datePublished')
        if time_tag and time_tag.get('content'):
            article_info['publish_time'] = time_tag['content']
            print(f"找到datePublished时间: {article_info['publish_time']}")
        else:
            # 尝试从其他meta标签获取时间
            meta_time = soup.find('meta', property='article:published_time')
            if meta_time:
                article_info['publish_time'] = meta_time.get('content', '').strip()
                print(f"找到article:published_time时间: {article_info['publish_time']}")
            else:
                # 尝试从页面元素获取时间
                time_elem = soup.find('span', class_='publish-time')
                if time_elem:
                    article_info['publish_time'] = time_elem.get_text(strip=True)
                    print(f"找到publish-time元素时间: {article_info['publish_time']}")
                else:
                    article_info['publish_time'] = '时间未找到'
                    print("未找到时间")

        # 解析作者
        author_tag = soup.find('span', class_='author-name')
        if author_tag:
            article_info['author'] = author_tag.get_text(strip=True)
            print(f"找到author-name作者: {article_info['author']}")
        else:
            author_tag = soup.find('a', class_='name')
            if author_tag:
                article_info['author'] = author_tag.get_text(strip=True)
                print(f"找到name作者: {article_info['author']}")
            else:
                # 尝试从其他元素获取作者
                author_elem = soup.find('span', class_='user-name')
                if author_elem:
                    article_info['author'] = author_elem.get_text(strip=True)
                    print(f"找到user-name作者: {article_info['author']}")
                else:
                    article_info['author'] = '作者未找到'
                    print("未找到作者")

        # 提取互动数据（点赞、评论、收藏、转发）
        # 这些数据通常在script标签或特定的div中，使用正则表达式提取
        script_tags = soup.find_all('script')
        print(f"开始从script标签提取互动数据，共{len(script_tags)}个script标签")
        for i, script in enumerate(script_tags):
            script_content = script.string
            if script_content:
                # 提取点赞数
                if article_info['likes'] == 0:
                    likes_match = re.search(r'likeCount\s*:\s*(\d+)', script_content)
                    if likes_match:
                        article_info['likes'] = int(likes_match.group(1))
                        print(f"在script[{i}]中找到likeCount: {article_info['likes']}")
                    else:
                        # 尝试其他模式
                        likes_match = re.search(r'likes\s*:\s*(\d+)', script_content)
                        if likes_match:
                            article_info['likes'] = int(likes_match.group(1))
                            print(f"在script[{i}]中找到likes: {article_info['likes']}")

                # 提取评论数
                if article_info['comments'] == 0:
                    comments_match = re.search(r'commentCount\s*:\s*(\d+)', script_content)
                    if comments_match:
                        article_info['comments'] = int(comments_match.group(1))
                        print(f"在script[{i}]中找到commentCount: {article_info['comments']}")
                    else:
                        # 尝试其他模式
                        comments_match = re.search(r'comments\s*:\s*(\d+)', script_content)
                        if comments_match:
                            article_info['comments'] = int(comments_match.group(1))
                            print(f"在script[{i}]中找到comments: {article_info['comments']}")

                # 提取收藏数
                if article_info['favorites'] == 0:
                    favorites_match = re.search(r'collectCount\s*:\s*(\d+)', script_content)
                    if favorites_match:
                        article_info['favorites'] = int(favorites_match.group(1))
                        print(f"在script[{i}]中找到collectCount: {article_info['favorites']}")
                    else:
                        # 尝试其他模式
                        favorites_match = re.search(r'collects\s*:\s*(\d+)', script_content)
                        if favorites_match:
                            article_info['favorites'] = int(favorites_match.group(1))
                            print(f"在script[{i}]中找到collects: {article_info['favorites']}")

                # 提取转发数
                if article_info['shares'] == 0:
                    shares_match = re.search(r'shareCount\s*:\s*(\d+)', script_content)
                    if shares_match:
                        article_info['shares'] = int(shares_match.group(1))
                        print(f"在script[{i}]中找到shareCount: {article_info['shares']}")
                    else:
                        # 尝试其他模式
                        shares_match = re.search(r'shares\s*:\s*(\d+)', script_content)
                        if shares_match:
                            article_info['shares'] = int(shares_match.group(1))
                            print(f"在script[{i}]中找到shares: {article_info['shares']}")

                # 如果所有数据都已找到，提前退出循环
                if (article_info['likes'] != 0 and 
                    article_info['comments'] != 0 and 
                    article_info['favorites'] != 0 and 
                    article_info['shares'] != 0):
                    print("所有互动数据已从script标签找到")
                    break

        # 如果通过script标签未找到所有数据，尝试从页面元素中提取
        print(f"script标签提取后的数据: 点赞={article_info['likes']}, 评论={article_info['comments']}, 收藏={article_info['favorites']}, 转发={article_info['shares']}")
        if article_info['likes'] == 0:
            likes_tag = soup.find('span', class_='like-count')
            if likes_tag:
                likes_text = likes_tag.get_text(strip=True)
                # 处理可能的中文数字（如"1.2万"）
                article_info['likes'] = parse_number(likes_text)
                print(f"从页面元素找到点赞数: {article_info['likes']}")
            else:
                print("未找到点赞数元素")

        if article_info['comments'] == 0:
            comments_tag = soup.find('span', class_='comment-count')
            if comments_tag:
                comments_text = comments_tag.get_text(strip=True)
                article_info['comments'] = parse_number(comments_text)
                print(f"从页面元素找到评论数: {article_info['comments']}")
            else:
                print("未找到评论数元素")

        if article_info['favorites'] == 0:
            favorites_tag = soup.find('span', class_='collect-count')
            if favorites_tag:
                favorites_text = favorites_tag.get_text(strip=True)
                article_info['favorites'] = parse_number(favorites_text)
                print(f"从页面元素找到收藏数: {article_info['favorites']}")
            else:
                print("未找到收藏数元素")

        if article_info['shares'] == 0:
            shares_tag = soup.find('span', class_='share-count')
            if shares_tag:
                shares_text = shares_tag.get_text(strip=True)
                article_info['shares'] = parse_number(shares_text)
                print(f"从页面元素找到转发数: {article_info['shares']}")
            else:
                print("未找到转发数元素")

        print(f"最终解析结果: {article_info}")


    except Exception as e:
        article_info['title'] = f'解析失败: {str(e)}'

    return article_info


def parse_number(text: str) -> int:
    """将包含中文数字的文本转换为整数

    Args:
        text: 包含数字的文本，如"123"、"1.2万"、"12.3万"

    Returns:
        转换后的整数
    """
    if not text:
        return 0

    # 移除所有非数字和非点字符
    number_text = re.sub(r'[^\d.]', '', text)
    if not number_text:
        return 0

    # 处理包含"万"的情况
    if '万' in text:
        try:
            return int(float(number_text) * 10000)
        except ValueError:
            return 0
    else:
        try:
            return int(float(number_text))
        except ValueError:
            return 0


def parse_toutiao_articles(urls: List[str]) -> List[Dict[str, any]]:
    """解析多个头条文章的URL，提取关键信息

    Args:
        urls: 头条文章的URL列表

    Returns:
        包含所有文章信息的列表，每个元素是一个包含文章信息的字典
    """
    results = []
    for url in urls:
        article_info = parse_toutiao_article(url)
        results.append(article_info)
    return results


if __name__ == '__main__':
    # 测试用例1: 使用提供的HTML内容进行解析
    with open('debug.html', 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    article = parse_toutiao_article('https://www.toutiao.com/article/7568756224737493556/', html=html_content)
    print(f"URL: {article['url']}")
    print(f"标题: {article['title']}")
    print(f"发布时间: {article['publish_time']}")
    print(f"作者: {article['author']}")
    print(f"点赞数: {article['likes']}")
    print(f"评论数: {article['comments']}")
    print(f"收藏数: {article['favorites']}")
    print(f"转发数: {article['shares']}")
    print('-' * 50)
    
    # 测试用例2: 使用网络请求获取页面内容并解析
    test_urls = [
        'https://www.toutiao.com/article/7568756224737493556/',
        'https://www.toutiao.com/article/7568115075689497138/?is_new_connect=0&is_new_user=0',
        'https://www.toutiao.com/article/7549644115357532722/?log_from=b369d96b5e864_1762243750307'
    ]

    articles = parse_toutiao_articles(test_urls)
    for article in articles:
        print(f"URL: {article['url']}")
        print(f"标题: {article['title']}")
        print(f"发布时间: {article['publish_time']}")
        print(f"作者: {article['author']}")
        print(f"点赞数: {article['likes']}")
        print(f"评论数: {article['comments']}")
        print(f"收藏数: {article['favorites']}")
        print(f"转发数: {article['shares']}")
        print('-' * 50)