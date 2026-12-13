# 中文音乐媒体库与选歌核心

对应PA08。独立索引、简繁规范化、全文及近似查询、别名、编号选择、显式播放和可恢复字节去重，不依赖聊天服务器。

## 使用

需要Python3.8+。基础功能标准库即可；完整简繁转换可安装`python3 -m pip install -r requirements-optional.txt`。没有OpenCC时仅使用有限内置映射，不声称完整简繁覆盖。

```bash
python3 -m phone_media --root ./my-music --data ./data scan
python3 -m phone_media --root ./my-music --data ./data search 绿袖子
python3 -m phone_media --root ./my-music --data ./data play --select 第二首
```

`scan --metadata`使用外部ffprobe读取标签。`search --artist 名称`支持字段过滤。检索只保存最多10项候选，不自动播放；`play --select 全部`或明确编号才调用外部mpv。模糊、歧义及越界选择会拒绝。独立组件没有语音采集、常驻播放器控制或LLM查询改写；这些集成能力在完整助手中。

```bash
python3 -m phone_media --root ./my-music --data ./data alias TRACK_ID '别名一|别名二'
python3 -m phone_media --root ./my-music --data ./data deduplicate
python3 -m phone_media --root ./my-music --data ./data deduplicate --apply
python3 -m phone_media --root ./my-music --data ./data restore --apply
```

去重默认不改文件，显式`--apply`才按字节摘要将重复项移到data下私有回收目录，保留清单并可恢复；同名不同内容不当作重复。先备份个人媒体库。示例命令里的目录必须换成自己实际有权限访问的位置。

此项目是小荣手机助手开发经历中提取的独立开源候选。代码按Apache-2.0发布，外部工具和依赖保留各自许可；不包含模型、私人录音、音乐、照片和书籍。

运行检查：

```bash
python3 tools/verify_repository.py
python3 tools/run_tests.py
```

初始快照v0.1.0。具体本地检查见`docs/VALIDATION.md`；GitHub CI、设备专项和模型实效分别记录，不能由源码测试推定。本地候选不代表远端已发布，真实状态见`OPEN_SOURCE_STATUS.json`。
