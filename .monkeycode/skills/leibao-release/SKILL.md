# 雷池 Release 平台访问 Skill

用于访问长亭科技雷池 release 平台，获取版本列表和补丁下载链接。

## 功能描述

- 获取雷池 20 系列的版本列表
- 获取指定版本的详细信息
- 提取版本的所有补丁列表（四列信息）
- 获取每个补丁的下载链接

## URL 结构

1. **版本列表页**：
   ```
   https://release.chaitin.net/product/version/47138d62-d59e-40b2-84e5-14de1fd5a971/list?title=%E9%9B%B7%E6%B1%A0%2020%20%E7%B3%BB%E5%88%97
   ```

2. **版本详情页**（需要版本 ID）：
   ```
   https://release.chaitin.net/product/version/47138d62-d59e-40b2-84e5-14de1fd5a971/{version_id}?title=%E9%9B%B7%E6%B1%A0%2020%20%E7%B3%BB%E5%88%97
   ```

3. **补丁详情页**（需要补丁 ID）：
   ```
   https://release.chaitin.net/product/patch/47138d62-d59e-40b2-84e5-14de1fd5a971/{patch_id}?type=preview&title=%E9%9B%B7%E6%B1%A0%2020%20%E7%B3%BB%E5%88%97
   ```

## 使用方法

### 获取 Cookie（首次使用需要）

1. 在浏览器中访问版本列表页
2. 完成钉钉登录
3. 按 F12 打开开发者工具 → Network 标签页
4. 刷新页面，复制请求头中的 Cookie 值

### 调用 Skill

#### 1. 获取所有版本列表

```
/leibao-release list "你的 Cookie 值"
```

**返回示例**：
```json
{
  "versions": [
    {
      "id": "70a4acb8-ac95-4fe5-8f17-a6695546dadb",
      "name": "23.01.014",
      "title": "SL-2025.0014",
      "date": "2025-03-08"
    }
  ]
}
```

#### 2. 获取版本详情（包含补丁列表）

```
/leibao-release version "你的 Cookie 值" "版本 ID"
```

**示例**：
```
/leibao-release version "SESSION_ID=xxx" "70a4acb8-ac95-4fe5-8f17-a6695546dadb"
```

**返回示例**：
```json
{
  "version": "23.01.014",
  "patches": [
    {
      "id": "c057321e-019a-42ad-9b8f-e66e660eeb31",
      "name": "SL-2025.0014-23.01.014_x86_p1",
      "description": "安全更新",
      "date": "2025-03-08",
      "size": "10.5 MB"
    }
  ]
}
```

补丁列表包含四列信息：补丁名称、描述、日期、大小

#### 3. 获取补丁下载链接

```
/leibao-release patch "你的 Cookie 值" "补丁 ID"
```

**示例**：
```
/leibao-release patch "SESSION_ID=xxx" "c057321e-019a-42ad-9b8f-e66e660eeb31"
```

**返回示例**：
```json
{
  "patch_name": "SL-2025.0014-23.01.014_x86_p1",
  "download_links": [
    {
      "url": "https://chaitin-release.oss-cn-beijing.aliyuncs.com/xxx",
      "filename": "SL-2025.0014-23.01.014_x86_p1-ba8ba97bea3a818cbffa1fe50105789c-amd64.upd",
      "size": "10.5 MB"
    }
  ]
}
```

#### 4. 一键获取某个版本的所有补丁下载链接（推荐）

```
/leibao-release all "你的 Cookie 值" "版本 ID"
```

**示例**：
```
/leibao-release all "SESSION_ID=xxx" "70a4acb8-ac95-4fe5-8f17-a6695546dadb"
```

**返回示例**：
```json
{
  "version": "23.01.014",
  "patches": [
    {
      "patch_name": "SL-2025.0014-23.01.014_x86_p1",
      "download_url": "https://chaitin-release.oss-cn-beijing.aliyuncs.com/xxx",
      "filename": "SL-2025.0014-23.01.014_x86_p1-ba8ba97bea3a818cbffa1fe50105789c-amd64.upd"
    }
  ]
}
```

## 注意事项

- Cookie 包含敏感信息，请勿泄露
- Cookie 有时效性，如果失效需要重新获取
- 访问频率过高可能触发平台的安全限制
- 补丁下载链接通常有时效性（OSS 签名有效期）
