from toutiao_parser import parse_toutiao_article

# 真实的头条文章URL
url = 'https://www.toutiao.com/article/7568756224737493556/'

# 解析文章
result = parse_toutiao_article(url)

# 打印结果
print('解析结果：')
print(f"URL: {result['url']}")
print(f"标题: {result['title']}")
print(f"发布时间: {result['publish_time']}")
print(f"作者: {result['author']}")
print(f"点赞数: {result['likes']}")
print(f"评论数: {result['comments']}")
print(f"收藏数: {result['favorites']}")
print(f"转发数: {result['shares']}")

# 验证结果是否符合预期
print('\n验证结果：')
expected = {
    "url": "https://www.toutiao.com/article/7568756224737493556/",
    "title": "清空抖音账号！或将告别",
    "publish_time": "2025-11-04 14:39",
    "author": "九派娱乐",
    "likes": 3,
    "comments": 7,
    "favorites": 0,
    "shares": 0
}

all_match = True
for key in expected:
    if result[key] != expected[key]:
        print(f"{key} 不匹配：预期 {expected[key]}, 实际 {result[key]}")
        all_match = False

if all_match:
    print('所有字段都匹配预期结果！')
else:
    print('有字段不匹配预期结果！')