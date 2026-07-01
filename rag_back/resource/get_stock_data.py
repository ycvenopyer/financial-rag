import akshare as ak
import os


def getADaily():
    os.makedirs("stock", exist_ok=True)
    for id in range(1, 20):
        try:
            s_id = "%06d" % id
            df = ak.stock_zh_a_hist(
                symbol=f"{s_id}",  # 股票代码
                period="daily",
                start_date="20240101",
                end_date="20250530",
                adjust="qfq"      # 复权方式
            )
            df.to_csv(f"./stock/{s_id}_a_daily.csv", index=False)
        except IOError:
            print("Error:"+IOError.strerror)
            continue

