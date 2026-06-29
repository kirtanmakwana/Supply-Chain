from icrawler.builtin import GoogleImageCrawler

google_crawler = GoogleImageCrawler(storage={'root_dir': 'test_images'})
google_crawler.crawl(keyword='Plain Khakhra high quality snack', max_num=1)
print("Crawl test complete!")
