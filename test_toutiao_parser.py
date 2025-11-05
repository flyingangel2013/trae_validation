import pytest
from unittest.mock import Mock, patch
import requests
from toutiao_parser import parse_toutiao_article, parse_toutiao_articles, parse_number


def test_parse_number():
    """测试数字解析函数"""
    assert parse_number('123') == 123
    assert parse_number('1.2万') == 12000
    assert parse_number('12.3万') == 123000
    assert parse_number('0') == 0
    assert parse_number('') == 0
    assert parse_number('abc') == 0
    assert parse_number('1.2.3万') == 0


def test_parse_toutiao_article_success():
    """测试成功解析头条文章"""
    # 模拟HTML内容
    mock_html = '''
    <html>
        <head>
            <meta itemprop="datePublished" content="2025-11-04 14:39">
        </head>
        <body>
            <h1 class="article-title">清空抖音账号！或将告别</h1>
            <span class="publish-time">2025-11-04 14:39</span>
            <span class="author-name">九派娱乐</span>
            <script>
                window.__INITIAL_STATE__ = {
                    articleInfo: {
                        likeCount: 3,
                        commentCount: 7,
                        collectCount: 0,
                        shareCount: 0
                    }
                };
            </script>
        </body>
    </html>
    '''

    with patch('toutiao_parser.get_page_content') as mock_get:
        # 配置mock返回HTML内容
        mock_get.return_value = mock_html

        # 测试解析函数
        url = 'https://www.toutiao.com/article/7568756224737493556/'
        result = parse_toutiao_article(url)

        # 验证结果
        assert result['url'] == url
        assert result['title'] == '清空抖音账号！或将告别'
        assert result['publish_time'] == '2025-11-04 14:39'
        assert result['author'] == '九派娱乐'
        assert result['likes'] == 3
        assert result['comments'] == 7
        assert result['favorites'] == 0
        assert result['shares'] == 0


def test_parse_toutiao_article_request_failure():
    """测试网络请求失败的情况"""
    with patch('toutiao_parser.get_page_content') as mock_get:
        # 模拟网络请求异常
        mock_get.side_effect = Exception('网络连接失败')

        # 测试解析函数
        url = 'https://www.toutiao.com/article/7568756224737493556/'
        result = parse_toutiao_article(url)

        # 验证结果
        assert result['url'] == url
        assert '解析失败' in result['title']
        assert result['likes'] == 0
        assert result['comments'] == 0
        assert result['favorites'] == 0
        assert result['shares'] == 0


def test_parse_toutiao_article_parse_failure():
    """测试HTML结构变化导致解析失败的情况"""
    # 模拟不符合预期的HTML内容
    mock_html = '<html><body><h1>测试标题</h1></body></html>'

    with patch('toutiao_parser.get_page_content') as mock_get:
        # 配置mock返回HTML内容
        mock_get.return_value = mock_html

        # 测试解析函数
        url = 'https://www.toutiao.com/article/7568756224737493556/'
        result = parse_toutiao_article(url)

        # 验证结果
        assert result['url'] == url
        assert result['title'] == '测试标题'  # 标题可以找到
        assert result['publish_time'] == '时间未找到'  # 时间找不到
        assert result['author'] == '作者未找到'  # 作者找不到
        assert result['likes'] == 0  # 互动数据找不到
        assert result['comments'] == 0
        assert result['favorites'] == 0
        assert result['shares'] == 0


def test_parse_toutiao_article_different_selectors():
    """测试使用不同的HTML选择器解析文章"""
    # 模拟使用不同class名称的HTML内容
    mock_html = '''
    <html>
        <body>
            <h1 class="title">中央部委发声！楼市的王炸政策，终于来了！</h1>
            <div class="meta">
                <span class="time">2025-11-02 21:11</span>
                <a class="name" href="#">墨染尘逸</a>
            </div>
            <div class="interaction">
                <span class="like-count">389</span>
                <span class="comment-count">127</span>
                <span class="collect-count">0</span>
                <span class="share-count">0</span>
            </div>
        </body>
    </html>
    '''

    with patch('toutiao_parser.get_page_content') as mock_get:
        # 配置mock返回HTML内容
        mock_get.return_value = mock_html

        # 测试解析函数
        url = 'https://www.toutiao.com/article/7568115075689497138/'
        result = parse_toutiao_article(url)

        # 验证结果
        assert result['url'] == url
        assert result['title'] == '中央部委发声！楼市的王炸政策，终于来了！'
        assert result['publish_time'] == '时间未找到'  # 因为没有使用publish-time类
        assert result['author'] == '墨染尘逸'  # 使用了name类
        assert result['likes'] == 389  # 使用了like-count类
        assert result['comments'] == 127  # 使用了comment-count类
        assert result['favorites'] == 0  # 使用了collect-count类
        assert result['shares'] == 0  # 使用了share-count类


def test_parse_toutiao_articles():
    """测试解析多个头条文章"""
    # 模拟三个不同的HTML响应
    mock_htmls = [
        '''
        <html>
            <h1 class="article-title">文章1</h1>
            <script>window.__INITIAL_STATE__ = {articleInfo: {likeCount: 10, commentCount: 5}};</script>
        </html>
        ''',
        '''
        <html>
            <h1 class="article-title">文章2</h1>
            <script>window.__INITIAL_STATE__ = {articleInfo: {likeCount: 20, commentCount: 10}};</script>
        </html>
        ''',
        '''
        <html>
            <h1 class="article-title">文章3</h1>
            <script>window.__INITIAL_STATE__ = {articleInfo: {likeCount: 30, commentCount: 15}};</script>
        </html>
        '''
    ]

    with patch('toutiao_parser.get_page_content') as mock_get:
        # 配置mock返回不同的HTML内容
        def mock_response(url, *args, **kwargs):
            if 'article/1' in url:
                return mock_htmls[0]
            elif 'article/2' in url:
                return mock_htmls[1]
            elif 'article/3' in url:
                return mock_htmls[2]
            return ''  # 默认返回空字符串

        mock_get.side_effect = mock_response

        # 测试解析函数
        test_urls = [
            'https://www.toutiao.com/article/1/',
            'https://www.toutiao.com/article/2/',
            'https://www.toutiao.com/article/3/'
        ]
        results = parse_toutiao_articles(test_urls)

        # 验证结果
        assert len(results) == 3
        assert results[0]['title'] == '文章1'
        assert results[0]['likes'] == 10
        assert results[1]['title'] == '文章2'
        assert results[1]['likes'] == 20
        assert results[2]['title'] == '文章3'
        assert results[2]['likes'] == 30


def test_parse_toutiao_article_with_chinese_numbers():
    """测试解析包含中文数字的互动数据"""
    # 模拟包含中文数字的HTML内容
    mock_html = '''
    <html>
        <body>
            <h1 class="article-title">测试文章</h1>
            <div class="interaction">
                <span class="like-count">1.2万</span>
                <span class="comment-count">5.6万</span>
                <span class="collect-count">123</span>
                <span class="share-count">456</span>
            </div>
        </body>
    </html>
    '''

    with patch('toutiao_parser.get_page_content') as mock_get_page_content:
        # 配置mock返回值
        mock_get_page_content.return_value = mock_html

        # 测试解析函数
        url = 'https://www.toutiao.com/article/test/'
        result = parse_toutiao_article(url)

        # 验证结果
        assert result['likes'] == 12000  # 1.2万转换为12000
        assert result['comments'] == 56000  # 5.6万转换为56000
        assert result['favorites'] == 123
        assert result['shares'] == 456


if __name__ == '__main__':
    pytest.main([__file__])