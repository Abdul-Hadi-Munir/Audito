"""One page object: all browser locators and actions stay here."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class BlogPage:
    def __init__(self, driver, url):
        self.driver = driver
        self.url = url
        self.wait = WebDriverWait(driver, 10)

    def open(self, path="/"):
        self.driver.get(self.url + path)

    def fill(self, name, text):
        field = self.wait.until(EC.visibility_of_element_located((By.NAME, name)))
        field.clear()
        if text:
            field.send_keys(text)

    def click(self, selector):
        self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector))).click()

    def heading(self):
        return self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "section.content > header h1"))).text

    def message(self):
        return self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".flash"))).text

    def nav_text(self):
        return self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "nav ul"))).text

    def register(self, name="ali", password="123456"):
        self.open("/auth/register")
        self.fill("username", name)
        self.fill("password", password)
        self.click('input[value="Register"]')

    def login(self, name="ali", password="123456"):
        self.open("/auth/login")
        self.fill("username", name)
        self.fill("password", password)
        self.click('input[value="Log In"]')

    def logout(self):
        self.click('a[href="/auth/logout"]')

    def open_create(self):
        self.click('a[href="/create"]')

    def open_edit(self):
        self.click('a[href$="/update"]')

    def create_post(self, title="My Post", body="Hello"):
        self.open_create()
        self.fill("title", title)
        self.fill("body", body)
        self.click('input[value="Save"]')

    def edit_post(self, title="Edited Post", body="Updated body"):
        self.open_edit()
        self.fill("title", title)
        self.fill("body", body)
        self.click('input[value="Save"]')

    def delete_post(self, confirm=True):
        self.open_edit()
        self.click('input[value="Delete"]')
        alert = self.wait.until(EC.alert_is_present())
        if confirm:
            alert.accept()
            self.wait.until(EC.url_to(self.url + "/"))
        else:
            alert.dismiss()

    def post_titles(self):
        return [item.text for item in self.driver.find_elements(By.CSS_SELECTOR, "article.post h1")]

    def post_bodies(self):
        return [item.text for item in self.driver.find_elements(By.CSS_SELECTOR, "article.post .body")]

    def can_edit(self):
        return bool(self.driver.find_elements(By.CSS_SELECTOR, 'a[href$="/update"]'))

    def title_is_required(self):
        field = self.wait.until(EC.visibility_of_element_located((By.NAME, "title")))
        return self.driver.execute_script("return arguments[0].validity.valueMissing", field)

    def required_missing(self, name):
        field = self.wait.until(EC.visibility_of_element_located((By.NAME, name)))
        return self.driver.execute_script("return arguments[0].validity.valueMissing", field)

    def field_value(self, name):
        return self.wait.until(EC.visibility_of_element_located((By.NAME, name))).get_attribute("value")

    def has_label(self, name):
        return bool(self.driver.find_elements(By.CSS_SELECTOR, f'label[for="{name}"]'))

    def password_is_masked(self):
        return self.wait.until(EC.visibility_of_element_located((By.NAME, "password"))).get_attribute("type") == "password"

    def refresh(self):
        self.driver.refresh()
        self.heading()

    def resize(self, width, height):
        self.driver.set_window_size(width, height)

    def horizontal_overflow(self):
        return self.driver.execute_script("return document.documentElement.scrollWidth > window.innerWidth")
