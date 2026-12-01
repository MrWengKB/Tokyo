# 东京亲子行程（2026/12/2–12/10）

中文行程网站：首页按日期列出行程，每项可点进独立详情页（地图、换乘、出租车上下车点、开放时间、门票、官网）。

修改内容：编辑 `tools/build.py` 里的数据，再运行 `python3 tools/build.py` 重新生成页面。

公寓和专车资料经过加密（`tools/apartment.enc.json`、`tools/car.enc.json`），网页上要输入密码才能看到。明文不放在仓库里；要更新时，把 `apartment.json`（含 password）和 `car.json` 放在仓库外的目录，再用 `TOKYO_SECRET_DIR=该目录 TOKYO_REENCRYPT=1 python3 tools/build.py` 重新加密。
