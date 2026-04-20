import json
import os
import csv
import io
from fastapi import FastAPI, Form, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse
from datetime import datetime
from dateutil.relativedelta import relativedelta

app = FastAPI()
DATA_FILE = "solar_data.json"

# --- 資料存取邏輯 ---
def load_data():
    if not os.path.exists(DATA_FILE):
        return {
            "sites": {}, 
            "cycles": {"案場巡檢": 1, "除草": 2, "高壓保養": 12}
        }
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# --- 網頁介面 (整合樣式與功能) ---
@app.get("/", response_class=HTMLResponse)
def index():
    data = load_data()
    start_date = datetime.now()
    schedules = []
    
    # 排程計算邏輯
    for site, info in data["sites"].items():
        clean_count = info.get("count", 0)
        address = info.get("address", "未提供地址")
        
        # 1. 計算清洗排程 (均分於一年內)
        if clean_count > 0:
            clean_interval = 12 // clean_count
            for i in range(clean_count):
                date = start_date + relativedelta(months=clean_interval * i)
                schedules.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "site": site,
                    "task": "💧 模組清洗",
                    "addr": address
                })

        # 2. 計算固定週期任務 (顯示未來三次)
        for task, cycle in data["cycles"].items():
            for i in range(3):
                date = start_date + relativedelta(months=cycle * i)
                schedules.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "site": site,
                    "task": f"🛠️ {task}",
                    "addr": address
                })
    
    # 按日期排序
    schedules = sorted(schedules, key=lambda x: x["date"])
    
    # 產生表格列
    rows = "".join([
        f"<tr><td>{s['date']}</td><td><strong>{s['site']}</strong><br><small style='color:#666'>{s['addr']}</small></td><td>{s['task']}</td></tr>" 
        for s in schedules
    ])
    
    # 整合 HTML 畫面
    return f"""
    <html>
        <head>
            <title>Jing Yi 太陽能維運管理系統</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                body {{ font-family: "Microsoft JhengHei", sans-serif; margin: 0; background-color: #f4f7f6; color: #333; }}
                .navbar {{ background-color: #1b5e20; color: white; padding: 15px; text-align: center; position: sticky; top: 0; z-index: 100; }}
                .container {{ max-width: 900px;