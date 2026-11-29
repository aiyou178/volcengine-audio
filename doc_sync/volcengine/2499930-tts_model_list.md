本文档汇总火山语音各产品线的可用模型及其支持的功能与参数，便于您在调用接口前确认所选模型的能力边界

## 音频创作
豆包音频生成模型 1.0 (Seed-Audio 1.0) 是业内首个可通过单条 Prompt 直接生成影视级音频的模型，支持文本、音频等多模态输入，显著降低声音创作门槛，兼顾高表现力与全要素覆盖。
注意
如果对某个参考音频较为满意，可使用声音复刻大模型将其注册为专属音色。此后调用时只需传入固定的 Speaker ID，无需每次重复上传同一参考音频。
豆包音频生成模型1.0（简称Seed Audio 1.0）的相关功能说明如下


| 功能 | Seed Audio 1.0 |
| --- | --- |
| 支持语种 | 中文、英文<br>可演绎方言口音，但不支持纯方言输出 |
| 参考生成限制 | - 文本<br>- prompt输入限制3k字符<br>- 在 prompt 中，单次用于合成人声的文本建议控制在 400 字符以内；若待合成文本过长，模型可能会在有限时长内加快语速以完成请求<br>- 图片：单次支持输入1张图片，支持base64编码或URL传入<br>- 音频：最多支持上传3条参考音频 |
| 接入方案 | 非流式http接口 |
| 音频时长 | 最长2min |
| 音频格式 | wav / mp3 / pcm / ogg_opus |
| 采样率 | 8K,16K,24K,48K |
| SSML | ❌ |
| AI生成标识 | ✅ |



## 语音合成
豆包语音合成大模型
基于新一代语音大模型，可将文本转化为自然流畅、富有表现力的高质量语音，广泛适用于智能助手、有声内容、数字人播报、智能客服等多种业务场景。
豆包声音复刻大模型
基于少量参考音频即可完成目标音色的复刻，生成贴近原声的合成音频，适用于个性化音色定制、品牌专属音色等场景。当前主要包含以下模型版本:
- 豆包声音复刻大模型 `seed-icl-2.0`：支持调用声音复刻接口生成的专属音色进行音频合成
注意
使用豆包声音复刻大模型（ICL）前，需先通过声音复刻接口完成目标音色的复刻
豆包语音合成大模型2.0（简称TTS2.0）、豆包声音复刻大模型（简称ICL 2.0）的功能差异对比如下


| 模型名称 | TTS 3.0 | TTS 2.0 | ICL 2.0 |
| --- | --- | --- | --- |
| 适用音色 | [豆包语音合成大模型3.0音色](https://docs.volcengine.com/docs/doubao-voice/voice-list-3-0-1?lang=zh) | [豆包语音合成大模型2.0音色](https://docs.volcengine.com/docs/6561/1257544?lang=zh) | 可使用声音复刻接口注册的音色 |
| 标签控制<br>[happy]哈喽朋友们，好久不见！ | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_5b65f36c2a362602747d3fe37cc29895.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_5b65f36c2a362602747d3fe37cc29895.png) |
| SSML | 仅支持标签 | 仅支持标签 | 仅支持标签 |
| 时间戳<br>`"enable_subtitle":True` | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_c8aca8eda799091da362ca37dc86bd2e.png) |
| 语音指令<br>`"context_texts":[]` | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_5b65f36c2a362602747d3fe37cc29895.png) |
| AIGC生成标识 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| Latex公式朗读 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |




模型支持语种

| 语种 | `language_code` | 语种 | `language_code` |
| --- | --- | --- | --- |
| 南非荷兰语 | `af` | 蒙古语 | `mn` |
| 阿姆哈拉语 | `am` | 马拉地语 | `mr` |
| 阿拉伯语 | `ar` | 马来语 | `ms` |
| 阿萨姆语 | `as` | 马耳他语 | `mt` |
| 阿斯图里亚斯语 | `ast` | 缅甸语 | `my` |
| 阿塞拜疆语 | `az` | 尼泊尔语 | `ne` |
| 白俄罗斯语 | `be` | 荷兰语 | `nl` |
| 保加利亚语 | `bg` | 挪威语 | `no` |
| 孟加拉语 | `bn` | 北索托语 | `nso` |
| 波斯尼亚语 | `bs` | 齐切瓦语 | `ny` |
| 加泰罗尼亚语 | `ca` | 奥克语 | `oc` |
| 宿务语 | `ceb` | 奥里亚语 | `ory` |
| 索拉尼库尔德语 | `ckb` | 旁遮普语 | `pa` |
| 捷克语 | `cs` | 波兰语 | `pl` |
| 威尔士语 | `cy` | 普什图语 | `ps` |
| 丹麦语 | `da` | 葡萄牙语（葡萄牙） | `pt` |
| 德语 | `de` | 葡萄牙语（巴西） | `pt-BR` |
| 希腊语 | `el` | 罗马尼亚语 | `ro` |
| 英语（美国） | `en` | 俄语 | `ru` |
| 英语（英国） | `en-GB` | 信德语 | `sd` |
| 西班牙语（西班牙） | `es` | 斯洛伐克语 | `sk` |
| 西班牙语（墨西哥） | `es-MX` | 斯洛文尼亚语 | `sl` |
| 爱沙尼亚语 | `et` | 修纳语 | `sn` |
| 波斯语 | `fa` | 阿尔巴尼亚语 | `sq` |
| 芬兰语 | `fi` | 塞尔维亚语 | `sr` |
| 菲律宾语 | `fil` | 瑞典语 | `sv` |
| 法语 | `fr` | 斯瓦希里语 | `sw` |
| 尼日利亚富拉语 | `fuv` | 泰米尔语 | `ta` |
| 加利西亚语 | `gl` | 泰卢固语 | `te` |
| 古吉拉特语 | `gu` | 塔吉克语 | `tg` |
| 豪萨语 | `ha` | 泰语 | `th` |
| 希伯来语 | `he` | 土耳其语 | `tr` |
| 印地语 | `hi` | 乌克兰语 | `uk` |
| 克罗地亚语 | `hr` | 乌姆本杜语 | `umb` |
| 匈牙利语 | `hu` | 乌尔都语 | `ur` |
| 亚美尼亚语 | `hy` | 乌兹别克语 | `uz` |
| 印度尼西亚语 | `id` | 越南语 | `vi` |
| 伊博语 | `ig` | 沃洛夫语 | `wo` |
| 冰岛语 | `is` | 科萨语 | `xh` |
| 意大利语 | `it` | 约鲁巴语 | `yo` |
| 日语 | `ja` | 粤语 | `yue` |
| 爪哇语 | `jv` | 中文 | `zh` |
| 格鲁吉亚语 | `ka` | 中文（北京话） | `zh-CN-x-beijing` |
| 坎巴语 | `kam` | 中文（长沙话） | `zh-CN-x-changsha` |
| 佛得角克里奥尔语 | `kea` | 中文（东北话） | `zh-CN-x-dongbei` |
| 哈萨克语 | `kk` | 中文（河南话） | `zh-CN-x-henan` |
| 高棉语 | `km` | 中文（湖北话） | `zh-CN-x-hubei` |
| 卡纳达语 | `kn` | 中文（客家话） | `zh-CN-x-kejia` |
| 韩语 | `ko` | 中文（闽南语） | `zh-CN-x-minnan` |
| 吉尔吉斯语 | `ky` | 中文（南昌话） | `zh-CN-x-nanchang` |
| 卢森堡语 | `lb` | 中文（南京话） | `zh-CN-x-nanjing` |
| 卢干达语 | `lg` | 中文（陕西话） | `zh-CN-x-shaanxi` |
| 林加拉语 | `ln` | 中文（山东话） | `zh-CN-x-shandong` |
| 老挝语 | `lo` | 中文（上海话） | `zh-CN-x-shanghai` |
| 立陶宛语 | `lt` | 中文（四川话） | `zh-CN-x-sichuan` |
| 卢奥语 | `luo` | 中文（台湾口音） | `zh-CN-x-taiwan` |
| 拉脱维亚语 | `lv` | 中文（唐山话） | `zh-CN-x-tangshan` |
| 毛利语 | `mi` | 中文（天津话） | `zh-CN-x-tianjin` |
| 马其顿语 | `mk` | 祖鲁语 | `zu` |
| 马拉雅拉姆语 | `ml` |  |  |




## 语音识别
豆包流式语音识别模型
豆包流式语音识别模型基于大模型能力，可将音频实时转写为文本，实现 "边说边出字" 的交互体验。模型提供两种调用模式以适配不同业务场景
- 双向流式：在说话过程中可逐字输出识别结果，并随着语义完整度持续修正，适用于实时会议字幕、直播字幕、智能外呼等需要即时呈现文字的场景。
- 流式输入：在说完一句话后输出该句的完整识别结果，适用于智能体对话、语音消息转写、语音输入法等以句子为单位处理语音的场景。
按计费方式划分，模型提供以下两个版本：
- 小时版 `volc.seedasr.sauc.duration`：按实际语音识别时长计费，支持“资源包预付费”和“按调用后付费”两种计费模式，详见[计费说明](/docs/6561/1359370?lang=zh)
- 并发版 `volc.seedasr.sauc.concurrent`：按并发数包月付费，不再收取时长费用 ；需在[控制台](https://console.volcengine.com/speech/new/purchase?ResourceID=volc.seedasr.sauc.duration&projectName=default)预付费购买并发资源，购买后在并发额度内不限时长使用。
豆包录音文件识别模型
支持将音频文件（<5小时）转写成文本数据，内置自动标点、语义顺滑、数字规整、智能分句等功能，可按需自由组合，适用于非实时的语音识别场景。
豆包录音文件识别模型提供三个版本，可根据对识别时效与成本的不同要求选择


| 模型版本 | 豆包录音文件识别标准版<br>`volc.seedasr.auc` | 豆包录音文件识别极速版<br>`volc.bigasr.auc_turbo` | 豆包录音文件识别闲时版<br>`volc.bigasr.auc_idle` |
| --- | --- | --- | --- |
| 基本介绍 | 上传录音文件后，通过查询接口获得结果 | 上传录音文件后快速返回结果，无需查询 | 利用闲时算力识别，成本更低 |
| 返回时间 | 适中，3h内返回 | 极速，30min音频10s返回 | 较慢，24h内返回 |
| 音频时长 | <5h | <2h | <5h |
| 文件大小 | <512MB | <100MB | <512MB |
| 音频格式 | raw / wav / mp3 / ogg | wav / mp3 / ogg | raw / wav / mp3 / ogg |


三个版本在功能支持上略有差异，对比如下:


| 功能项 | 豆包流式语音识别模型2.0 |  | 豆包录音文件识别模型2.0 |  |  |
| --- | --- | --- | --- | --- | --- |
| 接入方式 | 双向流式 | 流式输入 | 标准版 | 极速版 | 闲时版 |
| 支持语种 | 中英文 | 中英文、方言、小语种 | 中英文、方言、小语种 | 中英文、方言、小语种 | 中英文、方言、小语种 |
| 热词 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| 正则替换词 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| 敏感词过滤 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| 智能分句 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| 字/词时间戳 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| 上下文 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| 语义顺滑<br>`"enable_ddc":True`<br>目前仅支持中英文 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| 文本归一化<br>`"enable_itn":True`<br>开启后：“一九七零年”->“1970年” | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| 双声道识别 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_5b65f36c2a362602747d3fe37cc29895.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_5b65f36c2a362602747d3fe37cc29895.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| 输出语音停顿、分句、分词信息 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| 性别检测 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_5b65f36c2a362602747d3fe37cc29895.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_5b65f36c2a362602747d3fe37cc29895.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| 语种检测 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_5b65f36c2a362602747d3fe37cc29895.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_5b65f36c2a362602747d3fe37cc29895.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| 情绪检测 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_5b65f36c2a362602747d3fe37cc29895.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_5b65f36c2a362602747d3fe37cc29895.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| Function Call<br>支持音乐、地图领域的推荐词辅助识别 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_5b65f36c2a362602747d3fe37cc29895.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_5b65f36c2a362602747d3fe37cc29895.png) |
| 说话人分离 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_5b65f36c2a362602747d3fe37cc29895.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_5b65f36c2a362602747d3fe37cc29895.png) |



## 实时音视频
豆包端到端实时语音大模型是一款超拟人、低时延的实时语音交互模型，采用端到端架构直接处理语音输入与输出，在保证自然拟人表达的同时显著降低交互延迟，主要用于实现语音对话交互能力。目前提供以下版本:
豆包实时音视频模型 1.0（Doubao-Seed-Realtime 1.0）：融合音频、视频与文本，结合画面、声音及上下文理解用户意图，并以自然、低时延的语音回应。
S2S-全双工版本：具备更精准的意图理解、抗干扰和动态判停能力，能主动参与对话并自然处理插话、停顿及复杂环境噪声。其响应更快、误触发和误打断更少，多轮交流体验更接近真人对话。


| 功能 | Doubao-Seed-Realtime 1.0 | 全双工版本 |
| --- | --- | --- |
| 视觉画面理解 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_5b65f36c2a362602747d3fe37cc29895.png) |
| 判停与抗干扰 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| 精品音色<br>包含音色：vv、xiaohe、yunzhou、xiaotian | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| System Prompt配置 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| 复刻音色<br>支持声音复刻v3接口克隆的音色 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| 唱歌 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| 联网搜索 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| 热词 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| 正则替换词 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
| AIGC内容标识 | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) | ![Image](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_2204755b0a4036d4cab75d9a562fefdd.png) |
