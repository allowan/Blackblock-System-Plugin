from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
import time
import json 

courses={}
service = ChromeService(executable_path="./chromedriver-win64/chromedriver.exe")
options = webdriver.ChromeOptions()
options.add_argument("--headless")  # 启动无头模式
options.add_argument("--disable-gpu")  # 禁用 GPU
options.add_argument("--blink-settings=imagesEnabled=false") # 不加载图片
driver = webdriver.Chrome(service=service,options=options)


driver.get('https://www.bb.ustc.edu.cn/')
login_link = driver.find_element(By.LINK_TEXT, "登录") 
login_link.click()


username_input = WebDriverWait(driver, 100).until(
    EC.visibility_of_element_located((By.ID, "nameInput"))
)
username_input.send_keys("PB23061079")
password_input = driver.find_element(By.XPATH, "//input[@type='password']")
password_input.send_keys("robin_008")  # 输入密码
login_button = driver.find_element(By.ID, "submitBtn")
login_button.click()

WebDriverWait(driver, 10).until(
    EC.title_is("网络教学平台-中国科学技术大学")
)
print("网页标题:", driver.title)
login_link = driver.find_element(By.LINK_TEXT, "统一身份认证登录")
login_link.click()

WebDriverWait(driver, 10).until(
    EC.title_contains("欢迎")
)  
course_links = driver.find_elements(By.XPATH, "//a[contains(text(), '2025FA')]")
for link in course_links:
    course_name = link.text
    course_url = link.get_attribute("href")
    courses[course_name] = {
        "url": course_url,
        "assignments": []  # 这里存放该课程的作业
    }
for name,info in courses.items():
    driver.get(info["url"])
    hw_links = driver.find_elements(By.LINK_TEXT, "作业区")
    if hw_links:
        hw_links[0].click()  # 点击第一个找到的“作业区”链接
    else:
        continue  # 如果没找到，跳过
    assignment_links = driver.find_elements(By.XPATH, "//a[contains(@href, 'uploadAssignment')]")
    for a in assignment_links:
        assignment_info = {
            "title": a.text,                  # 作业标题
            "url": a.get_attribute("href"),   # 作业链接
            "ddl": "",                        # 可以后续抓取
            "content": "",                    # 可以后续抓取
            "submitted": False                # 初始状态
        }

        courses[name]["assignments"].append(assignment_info)
    for assignment in courses[name]["assignments"]:
        driver.get(assignment["url"])
        element = driver.find_elements(By.ID, "downloadPanelFileName")
        if element:
            assignment["submitted"] = True
            continue

        time.sleep(2)  # 等待页面加载完成
        try:
            # 找到 <p> 标签中的 span 中的文本
            content_element = driver.find_element(By.XPATH, "//li[@id='instructions']//div[@class='field']//div[@class='vtbegenerated']//p//span")
            content_text = content_element.text.strip()
            assignment["content"] = content_text
            print("提取的作业内容：", content_text)

        except Exception as e:
                try:
                    content_element = driver.find_element(By.XPATH, "//li[@id='instructions']//div[@class='field']//div[@class='vtbegenerated']//p")
                    content_text = content_element.text.strip()  # 获取文本并去除多余的空白字符
                    assignment["content"] = content_text
                    print("提取的文本：", content_text)
                except Exception as e:
                    # 如果都没有找到，则记录为未找到内容
                    content_text = "未找到作业内容"

        try:
            # 定位到包含日期和时间的 metaField 元素
            meta_field_element = driver.find_element(By.XPATH, "//div[@class='metaField']")
            
            # 提取日期部分（直接获取 metaField 中的文本）
            date_text = meta_field_element.text.split(" ")[0]  # 获取日期部分（不包含星期）
            
            # 提取时间部分（通过 class 属性）
            time_element = meta_field_element.find_element(By.XPATH, ".//span[@class='metaSubInfo']")
            time_text = time_element.text.strip()

            # 拼接日期和时间
            ddl = date_text + " " + time_text
            print("提取的截止日期和时间：", ddl)

            # 存储到 assignment_info 字典
            assignment["ddl"] = ddl

        except Exception as e:
            print("截止日期提取出错:", e)
            assignment["ddl"] = "未找到截止日期"

with open("courses_assignments.json", "w", encoding="utf-8") as f:
    json.dump(courses, f, ensure_ascii=False, indent=4)
print("更新完毕")
driver.quit()