import requests
from bs4 import BeautifulSoup

# 真实的头条文章URL
url = 'https://www.toutiao.com/article/7568756224737493556/'

# 设置User-Agent
headers = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

try:
    # 发送请求
    response = requests.get(url, headers=headers)
    response.raise_for_status()  # 检查请求是否成功
    
    # 保存HTML内容到文件
    with open('debug.html', 'w', encoding='utf-8') as f:
        f.write(response.text)
    
    print('HTML内容已保存到debug.html文件')
    
    # 解析HTML内容
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # 打印HTML结构的基本信息
    print('\nHTML结构分析：')
    print(f'标题标签：{soup.title}')
    print(f'标题内容：{soup.title.text if soup.title else "无标题"}')
    
    # 查找所有的h1标签
    h1_tags = soup.find_all('h1')
    print(f'\n所有h1标签：')
    for i, tag in enumerate(h1_tags):
        print(f'{i+1}. {tag}')
        print(f'   内容：{tag.text}')
        print(f'   class属性：{tag.get("class")}')
    
    # 查找所有的span标签
    span_tags = soup.find_all('span')
    print(f'\n前10个span标签：')
    for i, tag in enumerate(span_tags[:10]):
        print(f'{i+1}. {tag}')
        print(f'   内容：{tag.text}')
        print(f'   class属性：{tag.get("class")}')
        print(f'   id属性：{tag.get("id")}')
        print(f'   其他属性：{tag.attrs}')
    
    # 查找所有的div标签
    div_tags = soup.find_all('div')
    print(f'\n前10个div标签：')
    for i, tag in enumerate(div_tags[:10]):
        print(f'{i+1}. {tag}')
        print(f'   内容：{tag.text[:100]}...')
        print(f'   class属性：{tag.get("class")}')
        print(f'   id属性：{tag.get("id")}')
        print(f'   其他属性：{tag.attrs}')
        print()
        
except requests.exceptions.RequestException as e:
    print(f'请求失败：{e}')
    print(f'状态码：{response.status_code if "response" in locals() else "无"}')
    if "response" in locals():
        print(f'响应内容：{response.text[:1000]}...')
    
except Exception as e:
    print(f'其他错误：{e}')
    import traceback
    traceback.print_exc()