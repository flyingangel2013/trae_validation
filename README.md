# 头条文章解析器

一个用Python编写的头条文章解析器，可以提取头条文章的标题、发布时间、作者、点赞数、评论数、收藏数和转发数。

## 功能特性

- 解析头条文章的关键信息
- 处理网络请求失败和HTML结构变化的异常情况
- 支持解析多个头条文章URL
- 支持中文数字转换（如"1.2万"转换为12000）
- 提供单元测试覆盖主要功能和异常情况

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 基本使用

```python
from toutiao_parser import parse_toutiao_articles

# 头条文章URL列表
test_urls = [
    'https://www.toutiao.com/article/7568756224737493556/',
    'https://www.toutiao.com/article/7568115075689497138/?is_new_connect=0&is_new_user=0',
    'https://www.toutiao.com/article/7549644115357532722/?log_from=b369d96b5e864_1762243750307'
]

# 解析文章
articles = parse_toutiao_articles(test_urls)

# 打印结果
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
```

### 直接运行脚本

```bash
python toutiao_parser.py
```

## 函数说明

### parse_toutiao_article(url)

解析单个头条文章的HTML内容，提取关键信息。

参数：
- url: 头条文章的URL

返回：
- 包含文章信息的字典，键包括url、title、publish_time、author、likes、comments、favorites、shares
- 如果解析失败，相关字段会包含错误信息

### parse_toutiao_articles(urls)

解析多个头条文章的URL，提取关键信息。

参数：
- urls: 头条文章的URL列表

返回：
- 包含所有文章信息的列表，每个元素是一个包含文章信息的字典

### parse_number(text)

将包含中文数字的文本转换为整数。

参数：
- text: 包含数字的文本，如"123"、"1.2万"、"12.3万"

返回：
- 转换后的整数

## 异常处理

- 网络请求失败：返回的字典中title字段会包含"请求失败"的错误信息
- HTML结构变化：返回的字典中对应的字段会包含"未找到"的提示，数字字段默认为0
- 其他解析错误：返回的字典中title字段会包含"解析失败"的错误信息

## 单元测试

使用pytest运行单元测试：

```bash
pytest test_toutiao_parser.py -v
```

测试覆盖以下情况：
- 数字解析函数的正确性
- 成功解析头条文章
- 网络请求失败的情况
- HTML结构变化导致解析失败的情况
- 使用不同的HTML选择器解析文章
- 解析多个头条文章
- 解析包含中文数字的互动数据

## 注意事项

1. 头条网站的HTML结构可能会变化，导致解析失败。如果出现这种情况，需要更新解析函数中的选择器。
2. 频繁请求头条网站可能会被封禁IP，建议适当控制请求频率。
3. 本项目仅供学习和研究使用，请勿用于商业用途。

## 许可证

MIT License