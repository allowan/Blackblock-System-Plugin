from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException
import time
import json 
import os


def load_config():
    config_path = os.path.join(os.path.dirname(__file__), "config.json")
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)

def try_find(driver, by, value, timeout=3):
    try:
        return WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((by, value))
        )
    except TimeoutException:
        return None

config = load_config()

username = config["account"]["username"]
password = config["account"]["password"]
semester = config["semester"]


courses={}
service = ChromeService(executable_path="./chromedriver-win64/chromedriver.exe")
options = webdriver.ChromeOptions()
options.add_argument("--headless")  # 启动无头模式
options.add_argument("--disable-gpu")  # 禁用 GPU
options.add_argument("--blink-settings=imagesEnabled=false") # 不加载图片
driver = webdriver.Chrome(service=service,options=options)

driver.get('https://www.bb.ustc.edu.cn/')

MAX_STEP = 10  # 防死循环
for _ in range(MAX_STEP):

    print("当前标题:", driver.title)

    # ① 校外登录跳转页
    login_btn = try_find(driver, By.LINK_TEXT, "登录")
    if login_btn:
        print("检测到校外登录页，点击登录")
        login_btn.click()
        continue

    # ② 统一身份认证页面
    username_input = try_find(driver, By.ID, "nameInput")
    password_input = try_find(driver, By.XPATH, "//input[@type='password']")
    submit_btn = try_find(driver, By.ID, "submitBtn")

    if username_input and password_input and submit_btn:
        print("检测到统一身份认证页面，填写账号密码")
        username_input.send_keys(username)
        password_input.send_keys(password)
        submit_btn.click()
        continue

    # ③ 教学平台中“统一身份认证登录”
    cas_login = try_find(driver, By.LINK_TEXT, "统一身份认证登录")
    if cas_login:
        print("检测到教学平台入口，点击统一身份认证登录")
        cas_login.click()
        continue

    # ④ 判断是否已经到目标个人主页
    if "我的课程" in driver.page_source or "欢迎" in driver.title:
        print("✅ 已进入个人主页")
        break

    time.sleep(1)
else:
    raise RuntimeError("登录流程异常，未能进入目标页面")


course_links = driver.find_elements(
    By.XPATH,
    f"//a[contains(text(), '{semester}')]"
)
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