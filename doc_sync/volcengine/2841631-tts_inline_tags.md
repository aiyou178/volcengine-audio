说明：本文介绍豆包语音合成模型的音频标签（Inline Tag）能力：通过在待合成文本（text 参数）中直接嵌入情感与拟声标签，即可控制语音的情绪表达，或在指定位置插入笑声、叹息等非言语人声，无需调整复杂的音频参数，即可生成更具表现力的语音。本文提供标签清单、使用示例与落地建议，供接入参考。
注意：
- 不同链路支持的音频标签数量存在差异，单向流式接口支持全部82个音频标签；双向流式接口仅支持其中37个闭集合标签，需严格按集合内写法传入，超出范围的标签不生效，详见 [4.2 接口支持的标签范围]部分；
- 在双向流式链路下，若传入该链路不支持的标签，标签不会生效，且合成音频不会有对应效果。
- 注意：[happy]标签前的【中文名】仅供对照参考，api接入时需使用英文标签。

## 一、标签控制
SeedTTS3.0 系列模型不再使用`query cot`，而是更细粒度的使用行内标签直接写在待合成文本中（text 参数）中直接嵌入情感与富语言标签，用于控制语音的情感表达或在指定位置插入拟声效果（如笑声、叹息等），无需调整复杂的音频参数即可生成更具表现力的语音。

| 类型 | 英文标签 | 作用 |
| --- | --- | --- |
| 情绪：54个 | 【开心】[happy]、【兴奋】[excited]、【无聊】[bored]、【伤心】[sad]、【难受】[distressed]、【生气】[angry]、【紧张】[nervous]、【害怕】[fearful]、【惊慌】[panicked]、【惊讶】[surprised]、【厌恶】[disgusted]、【好奇】[curious]、【疑惑】[puzzled]、【自信】[confident]、【严肃】[serious]、【命令】[commanding]、【恳求】[pleading]、【安慰】[reassuring]、【讽刺】[sarcastic]、【笑着说】[laughing]、【哭着说】[crying]、【失望】[disappointed]、【绝望】[hopeless]、【急切】[desperate]、【懊恼】[frustrated]、【担心】[worried]、【尴尬】[embarrassed]、【内疚】[guilty]、【边想边说】[thoughtful]、【同情】[sympathetic]、【冷淡】[indifferent]、【极低音】[very low pitch]、【低音】[low pitch]、【高音】[high pitch]、【极高音】[very high pitch]、【极慢】[very slow]、【慢速】[slow]、【快速】[fast]、【极快】[very fast]、【极小声】[very quiet]、【小声】[quiet]、【大声】[loud]、【极大声】[very loud]、【匆忙地说】[hurried]、【结巴】[stammering]、【耳语】[whispering]、【轻柔】[soft]、【大喊】[shouting]、【嘟囔】[muttering]、【虚弱】[weak]、【疲惫】[tired]、【忍痛说】[in pain]、【喘着说】[panting]、【声音发抖】[trembling] | 调整后续文本的情绪与表达态度，包括开心、伤心、安抚、讽刺，以及边笑边说、边哭边说等状态。调整后续文本的音高、音量、语速、节奏与发声方式，以及疲惫、气促、声音颤抖等发声状态。 |
| 副语言：28个 | 【笑声】[laughs]、【轻笑】[chuckles]、【咯咯笑】[giggles]、【呜咽】[whimpers]、【哭声】[cries]、【抽泣】[sobs]、【放声哭】[wails]、【尖叫】[screams]、【嗤笑】[scoffs]、【吸气】[inhales]、【深吸气】[inhales deeply]、【倒吸气】[gasps]、【呼气】[exhales]、【急呼气】[exhales sharply]、【叹气】[sighs]、【急喘】[pants]、【喘鸣声】[wheezing]、【清嗓子】[clears throat]、【咳嗽声】[coughs]、【哼声】[grunts]、【痛哼】[groans]、【吸鼻子】[sniffs]、【喷嚏声】[sneezes]、【咂嘴】[smacks lips]、【弹舌】[clicks tongue]、【打哈欠】[yawns]、【狂笑】[laughing hysterically]、【吞咽】[swallows] | 在标签位置插入笑声、哭声、呼吸、咳嗽等非言语人声。 |




## 二、快速上手
直接在 text 文本中按需要插入标签即可，标签本身不会被朗读。
英文示例：


```
[in pain] Come on, push through it! My quads feel like they are literally tearing apart right now, but I have to get this weight up. [groans] Don't drop it now, lock out the knees! Almost there, just one more inch to go! [panting] Holy cow, I actually did it. [happy] I cannot believe I finally hit that personal record!
```


参考音频 Prompt：    添加标签后的合成效果：
中文示例：


```
[happy] 这家路边摊的麻辣烫绝了呀，我就说晚上出来吃宵夜准没错吧。[coughs] 我的妈呀，红油直接呛到气管里去了，辣死我了。[hurried] 快点快点，把你手边那瓶冰矿泉水递给我！[sighs] 总算活过来了，这口冰水简直是救命稻草。
```


参考音频 Prompt ：    添加标签后的合成效果：

更多实践示例：

| prompt | text | SeedTTS-3.0 |
| --- | --- | --- |
|  | `[sad]`到今天我也没能想明白，我们究竟是从哪一步开始，把原本好端端的两个人一点一点弄丢的，明明不久前还什么都好好的。`[sighs]`那些说好要一起去看的海、一起走过的老街、一起完成的一长串计划，如今再翻出来，只剩满满一页写好却再也用不上的安排。`[sniffs]`我一直以为眼泪早就流干了，可只要想到你转身离开时那个头也不回的背影，鼻腔里还是忍不住一阵阵发酸。`[crying]`我真的好想再当面问你一句，这么长的相处里，你有没有过哪怕一秒钟，是真的舍不得、真的想留下来的。`[sobbing]`可这句话我再也没有机会讲出口了，也不会再有人坐在我对面，认认真真给我一个答案了。 |  |
|  | `[coughs]`这嗓子从昨天夜里就跟被砂纸磨过一样，喝多少温水都压不下去，胸口还闷得慌。`[groans]`浑身骨头缝里都在发酸，一动就疼，量了体温三十九度二，脑袋昏昏沉沉像塞了一团棉花。`[tired]`连从床头挪到客厅倒杯水，我都得中途歇上两回，整个人一点力气都使不上来。`[sniffs]`鼻子彻底堵死了，一句话都得张着嘴才说得囫囵，这滋味实在是太难熬了。`[exhales sharply]`算了，先把退烧药按量吃下去，好好睡上一觉，剩下的事等我烧退了再慢慢收拾吧。 |  |
|  | `[tired]`今晚这酒喝得是真上头，我脑子晕乎乎的，可心里那点事反倒比平时看得更清楚了。`[sighs]`忙活了这么多年，回头一看，好像什么都攥在手里，又好像什么都没能真正留住。`[scoffs]`那些饭桌上称兄道弟的，真到你为难的时候，能有几个愿意搭把手，我心里早就有数了。`[groans]`别扶我，我没醉，就是这腿有点不听使唤，让我在这儿再多坐一会儿，吹吹风就好。`[exhales sharply]`算了，不说这些扫兴的了，难得今天能敞开聊，剩下的这杯，咱俩一口干了它。 |  |
|  | `[sad]`成绩单我翻来覆去看了好几遍，那个分数明明白白摆在那儿，我离及格线就差了那么一点点。`[crying]`为了这场考试，我整整熬了两个月的夜，笔记记满了三大本，可到头来还是没能考过。`[sniffs]`我不是怕被人笑话，我是不知道该怎么跟一直供我念书的爸妈开口，他们那么信我。`[desperately]`老师，求您帮我看看还有没有补考或者重修的路子，只要能再给我一次机会，我什么苦都愿意吃。`[sobbing]`我真的不甘心就这样被刷下来，这半年吃过的那些苦，我实在没法说服自己就这么算了。 |  |
|  | `[gasps]`我刚拉开衣柜门，里面猛地跳出个戴面具的人影，我当场就尖叫着弹开了老远。`[panicked]`那一瞬间我脑子彻底空白，心脏狂跳，手里的杯子啪一下摔在地上碎成了好几瓣。`[laughs]`结果面具一摘，是你这个臭小子，我说今天怎么一进门就鬼鬼祟祟的，原来在这儿埋伏。`[scoffs]`就你这演技也好意思吓人，那面具都歪得快挂不住了，还在这儿装神弄鬼半天。`[exhales sharply]`行了，先让我把这口气顺过来，心还在扑通扑通跳，这个仇我可给你记下了。 |  |
|  | `[sobbing]`At the memorial, holding his portrait, I couldn't get out a single complete sentence.` [crying]`He left so suddenly, just yesterday he promised to take me fishing this weekend. `[sniffs]`The white flowers in the hall sting my eyes, memories keep flooding up one after another.`[sad]`From now on, no one in this world will call me by the little name only he ever used. |  |
|  | `[clears throat]`Quiet in the meeting room please, let me clear my throat and read out this quarter's financials.`[surprised]`Net profit is up forty percent year over year, a number even the board didn't see coming.`[happy]`Everyone's hard work this half year paid off, the year-end bonus will not disappoint you.` [chuckles]`Don't celebrate too soon though, next year's target I'm bumping up a notch. |  |
|  | `[coughs]`A whole shift breathing the dust down the shaft, and the cough gets worse the moment I lie down at night. `[groans]`Bent over working underground for eight hours, my spine feels like it'll snap in two.`[tired]`The rotating shifts wrecked my body clock, day or night I can't sleep soundly. `[sighs]`A couple more years to save enough, then whatever it takes I'm finding easier work up top. |  |
|  | `[tired]`It's two in the morning, this proposal is on its seventh revision, my eyes are so dry the words are doubling up.` [sighs]`I really thought I'd wrap up tonight, but the client just tossed out the whole direction, so today was for nothing. [groans]My neck and shoulders are locked up like concrete, one turn and everything aches, I cannot sit in this chair another minute.`[frustrated]`What kills me most is the requirements change three times a day, I don't even know which version they actually want.` [exhales sharply]`Fine, let me catch my breath, brew a strong cup, whatever's left I'm forcing myself to finish tonight. |  |
|  | `[nervously]`I'm about to go on stage, hundreds of people out there, my heart's pounding so hard the script is trembling in my hand. `[stammers]`G-good evening everyone, the topic I'm, I'm sharing tonight is about the power of persistence.` [clears throat]`Allow me to adjust the mic height, and to catch my breath for a second. `[inhales deeply]`Okay, I'll take one deep breath, and now let's officially begin tonight's talk. |  |
|  | `[fearful]`I heard rustling in the living room in the middle of the night, I didn't dare take a single breath.` [gasps]`That dark shape is creeping along the wall, why is it drifting closer and closer to the bedroom door.`[panicked]`My phone is charging in the living room, right now I don't even have the guts to reach for it. `[shouting]`Who, who's there, I've already called the police, you'd better get out right now! |  |
|  | `[pants]`The last stretch to the summit was practically on all fours, my heart pounding so hard I could hear it. `[inhales deeply]`Reaching the top I bend over and gulp down the mountain air in deep breaths. `[groans]`My thighs are trembling like sifting flour, I have to brace on a rock just to stand back up.` [exhales sharply]`But looking at this sea of clouds below, every gasp and ache is completely worth it. |  |



## 三、使用最佳实践

## 3.1  用标签明确表达情绪，情绪转折处要切换标签
- 不加标签：


```
项目已经交付了。今晚一起吃饭吧。
```


- 加入情绪：


```
[happy] 项目已经交付了。今晚一起吃饭吧。
```


- 转折处未切换（情绪表达不充分）：


```
[sad] 原以为这次没机会了。刚收到通知，我们入选了！
```


- 在转折处明确切换（推荐）：


```
[sad] 原以为这次没机会了。[happy] 刚收到通知，我们入选了！
```



### 3.2 副语言标签不要与拟声词重复书写
- 不推荐：`[laughs] `哈哈哈，这个主意太好了！（标签已生成笑声，再写"哈哈哈"会重复）
- 推荐：`[laughs] `这个主意太好了！
- 情绪与拟声可组合使用：`[happy] `这个主意太好了！`[laughs] `我们今晚就试试。

### 3.3 只使用标签集合内的写法，不要自造标签
- 不支持的写法：`[开心到飞起] `我们终于入选了！
- 推荐集合中的写法：`[excited] `我们终于入选了！

## 四、接口使用说明

### 4.1 接口适用场景

###
|  | 场景 | 输入 | 输出 |
| --- | --- | --- | --- |
| 单向流式 | 一句话合成、有声书、客户攒包场景 | 输入一整段完整文本 | TTS音频流式输出 |
| 双向流式 | 上游为LLM、Voice Agent对话场景 | 输入流式文本片段 | TTS音频流式输出 |
| 一次性合成接口 | 离线场景 | 输入一整段完整文本 | 完整音频 |



### 4.2 接口支持的标签范围

### ssml输入模式和音频标签模式互斥，ssml模式下不支持音频标签

| 接口 | 模式 | 支持标签 | markdown支持 |
| --- | --- | --- | --- |
| 单向流式接口 | 音频标签模式，不支持ssml，通过发音词典方式支持指定音标音素 | [happy],[excited],[bored],[sad],[distressed],[angry],[nervous],[fearful],[panicked],[surprised],[disgusted],[disappointed],[hopeless],[desperate],[frustrated],[worried],[embarrassed],[guilty],[curious],[puzzled],[thoughtful],[confident],[serious],[commanding],[pleading],[reassuring],[sarcastic],[sympathetic],[indifferent],[very low pitch],[low pitch],[high pitch],[very high pitch],[very slow],[slow],[fast],[very fast],[very quiet],[quiet],[loud],[very loud],[hurried],[stammering],[whispering],[soft],[shouting],[muttering],[weak],[tired],[in pain],[panting],[laughing],[crying],[trembling],[laughs],[chuckles],[giggles],[whimpers],[cries],[sobs],[wails],[screams],[scoffs],[inhales],[inhales deeply],[gasps],[exhales],[exhales sharply],[sighs],[pants],[wheezing],[clears throat],[coughs],[grunts],[groans],[sniffs],[sneezes],[smacks lips],[clicks tongue],[yawns],[laughing hysterically],[swallows] | 支持markdown |
| 双向流式接口 | 音频标签模式，不支持ssml，通过发音词典方式支持指定音标音素 | [happy],[excited],[sad],[angry],[nervous],[fearful],[panicked],[surprised],[disgusted],[desperate],[frustrated],[sarcastic],[stammering],[whispering],[shouting],[muttering],[tired],[crying],[trembling],[laughs],[chuckles],[giggles],[sobs],[scoffs],[inhales deeply],[gasps],[exhales sharply],[sighs],[pants],[wheezing],[clears throat],[coughs],[groans],[sniffs],[sneezes],[yawns] | 默认支持音频标签，不再支持markdown中的链接解析 [link text](http://example.link) |
| 单向流式接口 | ssml模式，不支持音频标签 | 不支持标签 | 不支持 |



### 4.3 标签解析的限制
- 括号内容严格作为inlinetag提取；解析形式仅包括[]，业务需要保证括号内容就是inlinetag信息
- 仅支持英文括号，不支持中文括号
- 解析结果被查表过滤，不支持的括号内文本会被过滤掉也不会读出来；
- 如：[sad]合法，[*sad*]非法会被过滤掉，也不会被读出来
- 合法的inlinetag包括模型支持的标签、以及我们支持的11labs竞品支持的映射标签、以及部分相近单词（预防LLM幻觉）的标签（封闭集合）
- 括号长度要求，inlinetag长度不能超过指定长度（100字符），超长会被认为正常文本，会读出来
- 需打开Markdown过滤能力，由于inlinetag解析强制可能会破坏markdown语法
- 不支持和markdown语法嵌套
- 不支持括号嵌套
- 不支持语法不完整


```
# [inline tag] head text
*[inline tag] bold text*
[[[link text]]]
```


- 支持inlinetag的场景下不支持markdown的链接语法


```
[link text](http://link.example)
```


- 括号inlinetag作用域
- 控制类标签：控制类标签用于设定语音的情感或风格。将标签写在文本中，标签会作用于其后的所有文本，直到遇到下一个控制类标签，或因句子较长被自动切分为止。


```
# 在线服务会因为文本超长切轮（round）

round 1: [sad] Consider this your Battle Brief. This morning was about a quarter of the patrol we’d regularly fly, so normally we’d just be getting back about now and reporting our findings to the commander.

round 2: [sad]对round2几乎无作用

But for the sake of killing time, since we’re in this room as the reaction flight for this afternoon, let’s pretend we’d come across a newly fortified enemy outpost crossing our border… here.
```


- 副语言类标签：副语言类标签用于在文本的当前位置插入一段拟声效果，不影响前后文本的情感风格。

## 五、如何为文本添加标签
- 控制台一键添加：在控制台合成页面使用官方提供的标签生成能力，自动为文本打上标签。
![Diagram](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_4d0f6269ec51be7698d293044fca624c.png)![Diagram](https://portal.volccdn.com/obj/volcfe/cloud-universal-doc/upload_94f9c59bdbb4edf81623fbe7b578288c.png)
- 平台提供SeedTTS 3.0 合成文本优化技能，方便您对合成文本进行调优。
- 在本地项目中通过 Agent 安装：
-

```
请按照 https://doubao-speech.tos-cn-beijing.volces.com/skills.md 安装 seedtts30-pe。
```


      使用方式：在 Agent 对话框输入以下指令，开始调试合成文本。
-

```
请使用 seedtts30-pe Skill 优化以下合成文本，只优化文字，不生成音频：
<你的合成文本内容>
```


-
