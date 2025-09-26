import re
import csv
import os
from bs4 import BeautifulSoup
import urllib.request
from urllib.parse import urljoin
from urllib.request import Request

def parse_reviews(html_file, output_file=None, output_dir=None):
    # 如果没有指定输出文件名，则根据输入文件名生成
    if output_file is None:
        # 获取输入文件名（不含扩展名）
        base_name = os.path.splitext(os.path.basename(html_file))[0]
        # 生成输出文件名：原文件名+评论数据.csv
        output_file = f"{base_name}+评论数据.csv"
    
    # 如果指定了输出目录，则将输出文件路径设置为该目录下的文件
    if output_dir is not None:
        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)
        # 将输出文件路径设置为指定目录下的文件
        output_file = os.path.join(output_dir, os.path.basename(output_file))
    
    # 读取HTML文件
    with open(html_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 使用BeautifulSoup解析HTML
    soup = BeautifulSoup(content, 'html.parser')
    
    # 找到所有评论项
    review_items = soup.find_all('div', class_='list--itemBox--je_KNzb')
    
    # 准备存储解析结果
    reviews_data = []
    
    # 解析每个评论项
    for item in review_items:
        # 获取星级评分
        stars_filled = len(item.find_all('span', class_='comet-icon-starreviewfilled'))
        stars_half = len(item.find_all('span', class_='comet-icon-starhalfreview'))
        stars = stars_filled + (0.5 if stars_half > 0 else 0)
        
        # 获取评论内容
        review_elem = item.find('div', class_='list--itemReview--d9Z9Z5Z')
        review_text = review_elem.get_text().strip() if review_elem else ''
        
        # 只获取评论图片链接，不获取评论者头像
        # 评论图片在 list--itemThumbnail--AS560dm 类的元素中
        images = []
        thumbnails = item.find_all('div', class_='list--itemThumbnail--AS560dm')
        for thumbnail in thumbnails:
            img = thumbnail.find('img')
            if img and img.get('src'):
                # 处理图片URL，确保是完整的URL
                src = img.get('src')
                if src.startswith('//'):
                    src = 'https:' + src
                elif src.startswith('/'):
                    src = 'https://ae-pic-a1.aliexpress-media.com' + src
                # 清理为原始格式链接
                src = clean_image_url(src)
                # 只有当不是默认图片时才添加
                if '144x144.png' not in src and 'XXXXXXXXXX-240-240.png' not in src and 'XXXXXXXXXX' not in src:
                    images.append(src)
        
        # 存储数据
        review_data = [stars, review_text] + images
        reviews_data.append(review_data)
    
    # 确定最大图片数
    max_images = max([len(row) for row in reviews_data], default=2) if reviews_data else 2
    max_images = max_images - 2  # 减去星级和评语两列
    
    # 写入CSV文件
    with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        # 写入表头
        headers = ['星级', '评语'] + [f'图片{i+1}' for i in range(max_images)]
        writer.writerow(headers)
        
        # 写入数据
        for row in reviews_data:
            # 确保每行都有相同的列数
            while len(row) < len(headers):
                row.append('')
            writer.writerow(row)
    
    print(f"已成功解析 {len(reviews_data)} 条评论数据并保存到 {output_file}")
    print(f"CSV文件包含 {len(headers)} 列: {', '.join(headers)}")
    
    # 创建与CSV文件同名的文件夹用于存储图片
    # 如果指定了输出目录，则在该目录下创建文件夹
    if output_dir is not None:
        folder_name = os.path.join(output_dir, os.path.splitext(os.path.basename(output_file))[0])  # 去掉.csv扩展名
    else:
        folder_name = os.path.splitext(output_file)[0]  # 去掉.csv扩展名
        
    if not os.path.exists(folder_name):
        os.makedirs(folder_name)
        print(f"已创建图片存储文件夹: {folder_name}")
    
    # 下载图片并按规则命名
    download_images(reviews_data, headers, folder_name)
    
    return output_file

def clean_image_url(url):
    """清理图片URL，去除尺寸和格式后缀，获取原始图片链接"""
    # 处理AliExpress图片URL，去除_220x220.jpg_.webp这类后缀
    # 例如: https://ae-pic-a1.aliexpress-media.com/kf/Ad2d81b39ea1e4ce5b4285aa13aa7e296x.jpg_220x220.jpg_.webp
    # 转换为: https://ae-pic-a1.aliexpress-media.com/kf/Ad2d81b39ea1e4ce5b4285aa13aa7e296x.jpg
    
    # 先移除.webp后缀
    cleaned_url = re.sub(r'\.webp$', '', url)
    
    # 移除末尾的下划线
    cleaned_url = re.sub(r'_$', '', cleaned_url)
    
    # 处理形如 https://ae-pic-a1.aliexpress-media.com/kf/Ad2d81b39ea1e4ce5b4285aa13aa7e296x.jpg.jpg 的URL
    # 匹配模式：以.jpg.jpg结尾的URL
    if cleaned_url.endswith('.jpg.jpg'):
        cleaned_url = cleaned_url[:-4]  # 移除最后的.jpg
        return cleaned_url
    
    # 处理形如 https://gw.alicdn.com/tps/TB1CjX4LXXXXXbSXFXXXXXXXXXX-240-240.png 的URL
    # 匹配模式：-数字-数字.扩展名
    match = re.search(r'(.+?)-\d+-\d+\.(jpg|jpeg|png|gif|bmp)$', cleaned_url)
    if match:
        base_url = match.group(1) + '.' + match.group(2)
        return base_url
    
    # 处理形如 https://ae-pic-a1.aliexpress-media.com/kf/Ad2d81b39ea1e4ce5b4285aa13aa7e296x.jpg_220x220.jpg_.webp 的URL
    # 匹配模式：扩展名_数字x数字.扩展名_.webp 或扩展名_数字x数字.扩展名_
    match = re.search(r'(.+?\.(jpg|jpeg|png|gif|bmp))_(\d+x\d+)\.\2(_\.webp)?_?$', cleaned_url)
    if match:
        base_url = match.group(1)
        cleaned_url = f"{base_url}"
        return cleaned_url
    
    # 处理形如 https://ae-pic-a1.aliexpress-media.com/kf/Ad2d81b39ea1e4ce5b4285aa13aa7e296x.jpg_220x220.jpg 的URL
    match = re.search(r'(.+?\.(jpg|jpeg|png|gif|bmp))_(\d+x\d+)\.\2$', cleaned_url)
    if match:
        base_url = match.group(1)
        cleaned_url = f"{base_url}"
        return cleaned_url
    
    # 处理其他带下划线和尺寸的模式
    match = re.search(r'(.+?\.(jpg|jpeg|png|gif|bmp))_.*$', cleaned_url)
    if match:
        cleaned_url = match.group(1)
        return cleaned_url
    
    return cleaned_url

def download_images(reviews_data, headers, folder_name):
    """下载图片并按行数+列名规则命名"""
    image_count = 0
    
    # 遍历每行数据（从CSV文件的第2行开始，因为第1行是表头）
    for row_idx, row in enumerate(reviews_data, start=2):  # 从第2行开始（CSV文件中的行数）
        # 遍历图片列（从第3列开始，即图片1列）
        for col_idx in range(2, len(row)):  # 前两列是星级和评语
            image_url = row[col_idx]
            if image_url and image_url.strip():  # 如果URL不为空
                try:
                    # 生成图片文件名：行数+列名
                    col_name = headers[col_idx]  # 获取列名（图片1, 图片2等）
                    image_filename = f"{row_idx}_{col_name}"
                    
                    # 获取文件扩展名（从URL中提取）
                    url_path = urllib.parse.urlparse(image_url).path
                    ext = os.path.splitext(url_path)[1]
                    
                    # 如果没有扩展名，尝试从URL中提取
                    if not ext:
                        match = re.search(r'\.(\w+)', image_url)
                        if match:
                            ext = '.' + match.group(1)
                        else:
                            ext = ".jpg"  # 默认扩展名
                    
                    # 确保扩展名以点开头
                    if not ext.startswith('.'):
                        ext = '.' + ext
                    
                    # 完整的图片文件路径
                    image_filepath = os.path.join(folder_name, image_filename + ext)
                    
                    # 下载图片
                    print(f"正在下载图片: {image_url}")
                    try:
                        # 添加请求头来模拟浏览器访问
                        req = Request(image_url, headers={
                            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                            'Referer': 'https://www.aliexpress.com/'
                        })
                        # 使用urlopen和Request对象来下载图片
                        with urllib.request.urlopen(req, timeout=30) as response:
                            with open(image_filepath, 'wb') as f:
                                f.write(response.read())
                        image_count += 1
                        print(f"已下载图片: {image_filename + ext}")
                    except Exception as e:
                        print(f"下载图片失败 {image_url}: {str(e)}")
                        # 尝试不带请求头的方式
                        try:
                            urllib.request.urlretrieve(image_url, image_filepath)
                            image_count += 1
                            print(f"已下载图片: {image_filename + ext}")
                        except Exception as e2:
                            print(f"不带请求头也失败 {image_url}: {str(e2)}")
                except Exception as e:
                    print(f"处理图片时出错 {image_url}: {str(e)}")
    
    print(f"总共下载了 {image_count} 张图片到文件夹: {folder_name}")