import pyautogui
import time
import cv2
import numpy as np
import sys
import keyboard

# 配置
RUN_TIME = 60 * 60 * 12   # 运行时间（秒）
START_BIN_PNG = "start.png"  # 启动按钮截图
FAIL_IMG = "fail.png"    # 失败提示截图
FAIL_IMG2 = "fail2.png"   # 失败提示截图2
LEARN_BTN_IMG = "learn.png"   # 学习按钮截图
ITCH_BTN_IMG = "itch.png"     # 挠痒按钮截图
RED_ALERT_IMG = "red.png"     # 红色监管提示截图
BLUE_ALERT_IMG = "blue.png"   # 蓝色普通提示截图
JINDU_IMG = "jindu.png"        # 进度条截图
RESTART_IMG = "restart.png"  # 重启按钮截图

RED_TINE_LAST = time.time()  # 上次检测到红色监管的时间
ITCH_FLAG = False  # 是否正在挠痒

pyautogui.PAUSE = 0  # 设置为0，动作更快

def safe_locate(img, confidence=0.6):
    try:
        return pyautogui.locateCenterOnScreen(img, confidence=confidence)
    except pyautogui.ImageNotFoundException:
        return None

def safe_long_press(itch_pos, check_red_func, duration=1.5, interval=0.1):
    """
    itch_pos: 挠痒按钮位置 (x, y)
    check_red_func: 一个函数，返回 True 表示在监管状态
    duration: 总长按时间
    interval: 每次检测的间隔
    """
    pyautogui.mouseDown(itch_pos)
    start = time.time()

    while time.time() - start < duration:
        if check_red_func():
            print("⚠️ 检测到监管状态，立即松开！")
            break
        jindu_pos = safe_locate(JINDU_IMG, confidence=0.95)
        if jindu_pos:
            print("检测到进度条，提前结束挠痒")
            break
        time.sleep(interval)

    pyautogui.mouseUp()

def main():
    global RED_TINE_LAST
    global ITCH_FLAG
    start = time.time()
    print("开始自动化运行，运行时长:", RUN_TIME, "秒")

    start_pos = safe_locate(START_BIN_PNG, confidence=0.6)
    if start_pos:
        pyautogui.click(start_pos)
        print("点击启动按钮")
    else:
        print("未找到启动按钮，程序退出。")
        sys.exit(1)

    while True:
        if time.time() - start > RUN_TIME:
            print("时间到，自动退出。")
            sys.exit(0)

        # 检测 Ctrl+Q
        if keyboard.is_pressed("ctrl+q"):
            print("检测到 Ctrl+Q，退出程序。")
            sys.exit(0)

        if safe_locate(FAIL_IMG, confidence=0.8) or safe_locate(FAIL_IMG2, confidence=0.8):
            print("检测到失败提示，尝试重新启动。")
            time.sleep(0.5)
            if safe_locate(RESTART_IMG, confidence=0.6):
                pyautogui.click(safe_locate(RESTART_IMG, confidence=0.6))
                print("点击重启按钮")
                time.sleep(0.1)
                if start_pos:
                    pyautogui.click(start_pos)
                    print("点击启动按钮")
                else:
                    print("未找到启动按钮，程序退出。")
                    sys.exit(1)
            else:
                print("未找到重启按钮，程序退出。")
                sys.exit(1)

        red_state = safe_locate(RED_ALERT_IMG, confidence=0.8)
        learn_pos = safe_locate(LEARN_BTN_IMG, confidence=0.8)
        itch_pos = safe_locate(ITCH_BTN_IMG, confidence=0.8)
        blue_state = safe_locate(BLUE_ALERT_IMG, confidence=0.8)
        #jindu_pos = safe_locate(JINDU_IMG, confidence=0.8)

        if red_state == None and blue_state == None and learn_pos == None and itch_pos == None:
            print("未检测到任何状态，可能程序卡死，尝试重新启动。")
            time.sleep(0.2)
            if safe_locate(RESTART_IMG, confidence=0.6):
                pyautogui.click(safe_locate(RESTART_IMG, confidence=0.6))
                print("点击重启按钮")
                time.sleep(0.1)
                if start_pos:
                    pyautogui.click(start_pos)
                    print("点击启动按钮")
                else:
                    print("未找到启动按钮，程序退出。")
                    sys.exit(1)
            else:
                print("未找到重启按钮，程序退出。")
                sys.exit(1)

        if red_state and learn_pos:
            RED_TINE_LAST = time.time()
            ITCH_FLAG = False
            for _ in range(100):
                pyautogui.click(learn_pos)
            print("监管状态 → 点击学习")

        if blue_state:
            if learn_pos:
                for i in range(100):
                    pyautogui.click(learn_pos)
                print("正常状态 → 学习+1")

            if itch_pos:
                print(time.time() - RED_TINE_LAST)
                if (time.time() - RED_TINE_LAST < 5) and (not ITCH_FLAG):
                    print("刚刚检测到监管，安全挠痒")
                    ITCH_FLAG = True
                    safe_long_press(itch_pos, lambda: safe_locate(RED_ALERT_IMG, confidence=0.8), duration=0.8, interval=0.001)
                    print("正常状态 → 挠痒")

        time.sleep(0.01)

if __name__ == "__main__":
    main()
