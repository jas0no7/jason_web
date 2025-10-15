#!/usr/bin/env python3
"""
充电桩数据爬虫
用于从星星充电平台获取充电桩数据
"""
import requests
import time
import hashlib
import urllib.parse
import json
import os
import sys

# 添加项目路径到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def main():
    """主函数"""
    try:
        # 读取城市列表
        with open('sc_city.json', 'r', encoding='utf-8') as f:
            city_list = json.load(f)
        
        all_stations = []
        
        for city in city_list:
            city_name = city["city"]
            lat = city["lat"]
            lng = city["lng"]
            positCity = city["positCity"]
            timestamp = str(int(time.time() * 1000))
            nonce = "c6a476f1-a1d1-460a-aa2b-cc6e39f4a278"
            
            data = {
                "allStation": "1",
                "equipmentType": "0",
                "lat": lat,
                "lng": lng,
                "nonce": nonce,
                "orderType": "1",
                "page": "1",
                "pagecount": "10",
                "radius": "10000",
                "stubGroupTypes": "0,1",
                "timestamp": timestamp,
                "positCity": positCity
            }
            
            url = "https://gateway.star-charge.com/apph5/xcxApiV2/wechat/stubGroup/list/query/noUser"


            def make_param_string(params, sort_keys=False):
                """
                把 params(dict) 转成 "k=v&k2=v2" 形式（不做额外编码）。
                如果需要按 key 排序，设 sort_keys=True。
                注意：如果小程序在生成签名前对值做了 encode/trim 等处理，也要同步。
                """
                items = params.items()
                if sort_keys:
                    items = sorted(items, key=lambda x: x[0])
                parts = []
                for k, v in items:
                    # 如果值为非字符串，先转成字符串；如果小程序会 encode，请在这里做 encode
                    parts.append(f"{k}={v}")
                return "&".join(parts)

            def md5_hex(s: str) -> str:
                return hashlib.md5(s.encode('utf-8')).hexdigest()

            def calc_x_ca_signature(params: dict, timestamp: str, sort_keys=False) -> str:
                """
                计算 X-Ca-Signature：
                  step1 = md5(param_string)
                  step2 = md5(step1 + timestamp)
                  返回大写 hex
                """
                param_str = make_param_string(params, sort_keys=sort_keys)
                step1 = md5_hex(param_str)
                step2 = md5_hex(step1 + str(timestamp))
                return step2.upper()

            # 计算签名
            sig = calc_x_ca_signature(data, timestamp, sort_keys=False)
            print(f"正在获取 {city_name} 的数据...")

            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36 MicroMessenger/7.0.20.1781(0x6700143B) NetType/WIFI MiniProgramEnv/Windows WindowsWechat/WMPF WindowsWechat(0x63090a1b)XWEB/14185",
                "Content-Type": "application/x-www-form-urlencoded",
                "sid": "1760063732385",
                "X-Ca-Signature": sig,
                "X-Ca-Timestamp": timestamp,
                "x-uid": "ozGb50GA8a8SEq5jomuK8s3QNI0c",
                "Authorization": "",
                "did": "",
                "xweb_xhr": "1",
                "userId": "[object Undefined]",
                "channel-id": "100",
                "appVersion": "7.42.0.2",
                "Sec-Fetch-Site": "cross-site",
                "Sec-Fetch-Mode": "cors",
                "Sec-Fetch-Dest": "empty",
                "Referer": "https://servicewechat.com/wxb8e2ba3a621b447d/289/page-frame.html",
                "Accept-Language": "zh-CN,zh;q=0.9"
            }

            try:
                response = requests.post(url, headers=headers, data=data, timeout=30)
                response.raise_for_status()
                
                result = response.json()
                
                # 提取充电桩数据
                if result.get('data') and result['data'].get('list'):
                    stations = result['data']['list']
                    all_stations.extend(stations)
                    print(f"成功获取 {city_name} 的 {len(stations)} 个充电桩")
                else:
                    print(f"{city_name} 未找到充电桩数据")
                
                # 添加延迟避免请求过快
                time.sleep(1)
                
            except requests.exceptions.RequestException as e:
                print(f"获取 {city_name} 数据失败: {e}")
            except json.JSONDecodeError as e:
                print(f"解析 {city_name} 响应失败: {e}")
        
        # 保存所有数据到文件
        output_data = {
            'success': True,
            'total_count': len(all_stations),
            'timestamp': time.time(),
            'data': all_stations
        }
        
        with open("response.json", "w", encoding="utf-8") as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        
        print(f"爬虫执行完成！共获取 {len(all_stations)} 个充电桩数据")
        return True
        
    except Exception as e:
        print(f"爬虫执行异常: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

