# LibreOJ: World Finals 2018–2025 under Chinese titles (2026-12-09)

LibreOJ (loj.ac) has the ICPC World Finals 2017–2025 and CERC 2018 as tagged problem groups. World Finals 2017 and CERC 2018 keep their English titles and were linked by title on 2026-11-14. World Finals 2018–2025 are there under Chinese titles: 90 problems, numbers 6403–6994. They are now linked: **95 links in 8 problem sets** (five problems are in both wf-2022 and wf-2023).

Earlier I said LibreOJ might be dead. It isn't. The site works; only the browser's CORS check blocked the console script. Calling the API directly (`api.loj.ac/api/problem/getProblem`, `queryProblemSet`) from the shell worked.

## How each problem was checked

Per Fredrik's ruling, no problem is matched by letter alone.

- **86 problems by samples.** Every sample input and output on LibreOJ was compared with Kattis's official sample files for each World Finals problem in the year. Each of the 86 matched exactly one problem, and that problem is the one the translated title names.
- **4 problems against the official PDFs.** These have no sample files to compare, because they are interactive or Kattis has no sample zip for them. Their interaction rules, limits and sample exchanges were read against the official problem PDFs:
  - 6797 QC QC (wf-2020 H)
  - 6928 斯芬克斯的谜语 *Sīfēnkèsī de míyǔ*, "riddle of the Sphinx" (wf-2022 W and wf-2023 A)
  - 6982 我现在在哪里？ *wǒ xiànzài zài nǎlǐ?*, "where am I now?" (wf-2024, no letter in the catalogue)
  - 6991 老虎机 *lǎohǔjī*, "slot machine", literally "tiger machine" (wf-2025 I)
- **Every title translated.** All 90 translations agree with our titles. A few Chinese titles render wordplay freely rather than literally; those are marked "free" in the table below.

wf-2024 Billboards, Kindergarten and Where Am I Now? have no letter in the catalogue. They are linked by problem, the same as the others.

## Files

- `data/judge-links-2026-12-09-loj.txt`: the import list.
- `data/judge-links-2026-12-09-loj-checks.json`: the per-problem checks.
- The `judges.yaml` note for `loj` has been updated.

## The 90 titles

| LOJ | Set, letter | Chinese | Pinyin | English | Our title | Check |
|---|---|---|---|---|---|---|
| 6403 | wf-2018 A | 赶飞机 | gǎn fēijī | catch the plane | Catch the Plane | samples |
| 6404 | wf-2018 B | 逗号播撒机 | dòuhào bōsǎ jī | comma-sprinkling machine | Comma Sprinkler | samples |
| 6405 | wf-2018 C | 征服世界 | zhēngfú shìjiè | conquer the world | Conquer The World | samples |
| 6406 | wf-2018 D | 绿宝石之岛 | lǜbǎoshí zhī dǎo | island of emeralds (lit. green gems) | Gem Island | samples |
| 6407 | wf-2018 E | 跳过罪恶 | tiàoguò zuì'è | jump over crime | Getting a Jump on Crime | samples |
| 6408 | wf-2018 F | 随波逐流 | suí bō zhú liú | go with the flow (idiom, lit. drift with the waves) | Go with the Flow | samples |
| 6409 | wf-2018 G | 熊猫保护区 | xióngmāo bǎohùqū | panda reserve | Panda Preserve | samples |
| 6410 | wf-2018 H | 单割故障 | dān gē gùzhàng | single-cut failure | Single Cut of Failure | samples |
| 6411 | wf-2018 I | 三角形 | sānjiǎoxíng | triangles | Triangles | samples |
| 6412 | wf-2018 J | 骑士之旅 | qíshì zhī lǚ | the knight's tour | Uncrossed Knight's Tour | samples |
| 6413 | wf-2018 K | 无线光纤 | wúxiàn guāngxiān | wireless fibre | Wireless is the New Fiber | samples |
| 6577 | wf-2019 A | 瓷砖 | cízhuān | ceramic tiles | Azulejos | samples |
| 6578 | wf-2019 B | 美丽的桥梁 | měilì de qiáoliáng | beautiful bridges | Beautiful Bridges | samples |
| 6579 | wf-2019 C | 事后检查 | shìhòu jiǎnchá | checking after the fact | Checks Post Facto | samples |
| 6580 | wf-2019 D | 环状 DNA | huánzhuàng DNA | circular DNA | Circular DNA | samples |
| 6581 | wf-2019 E | 断头路探测者 | duàntóulù tàncèzhě | dead-end detector | Dead-End Detector | samples |
| 6582 | wf-2019 F | 雨落葡萄园 | yǔ luò pútáoyuán | rain falls on the vineyard | Directing Rainfall | samples |
| 6583 | wf-2019 G | 何以伊名始 | hé yǐ yī míng shǐ | with what does her name begin (classical Chinese; free) | First of Her Name | samples |
| 6584 | wf-2019 H | Hobson 的火车 | Hobson de huǒchē | Hobson's trains | Hobson's Trains | samples |
| 6585 | wf-2019 I | 机器人 Karel | jīqìrén Karel | Karel the robot | Karel the Robot | samples |
| 6586 | wf-2019 J | 迷你高尔夫 | mínǐ gāo'ěrfū | mini golf | Miniature Golf | samples |
| 6587 | wf-2019 K | 交通堵塞 | jiāotōng dǔsè | traffic jam | Traffic Blights | samples |
| 6790 | wf-2020 A | 扑克牌学 | pūkèpái xué | the study of playing cards (pun; free) | Cardiology | samples |
| 6791 | wf-2020 B | 限速的代价 | xiànsù de dàijià | the cost of speed limits | The Cost of Speed Limits | samples |
| 6792 | wf-2020 C | 穹顶 | qióngdǐng | domes | Domes | samples |
| 6793 | wf-2020 D | 基因折叠 | jīyīn zhédié | gene folding | Gene Folding | samples |
| 6794 | wf-2020 E | 地形生成器 | dìxíng shēngchéngqì | terrain generator | Landscape Generator | samples |
| 6795 | wf-2020 F | 地脉 | dìmài | ley lines (lit. earth veins) | Ley Lines | samples |
| 6796 | wf-2020 G | 机会成本 | jīhuì chéngběn | opportunity cost | Opportunity Cost | samples |
| 6797 | wf-2020 H | QC QC | — | — | QC QC | PDF (interactive) |
| 6798 | wf-2020 I | 任务游戏 | rènwù yóuxì | quest game | Quests | samples |
| 6799 | wf-2020 J | 清雪（没）问题 | qīng xuě (méi) wèntí | snow clearing, (no) problem | 'S No Problem | samples |
| 6800 | wf-2020 K | 太空墙壁 | tàikōng qiángbì | space walls | Space Walls | samples |
| 6801 | wf-2020 L | 扫战利品 | sǎo zhànlìpǐn | sweep up the loot (pun; free) | Sweep Stakes | samples |
| 6802 | wf-2020 M | 后缀数位 | hòuzhuì shùwèi | suffix digits | Trailing Digits | samples |
| 6803 | wf-2020 N | 胜利者，我们的向量是什么？ | shènglìzhě, wǒmen de xiàngliàng shì shénme? | victor, what is our vector? | What's Our Vector, Victor? | samples |
| 6804 | wf-2020 O | 这是哪个星球？！ | zhè shì nǎge xīngqiú?! | which planet is this?! | Which Planet is This?! | samples |
| 6852 | wf-2021 A | 晶体侧风 | jīngtǐ cèfēng | crystal crosswind | Crystal Crosswind | samples |
| 6853 | wf-2021 B | 地下城探测者 | dìxiàchéng tàncèzhě | dungeon explorer | Dungeon Crawler | samples |
| 6854 | wf-2021 C | 公平分配 | gōngpíng fēnpèi | fair division | Fair Division | samples |
| 6855 | wf-2021 D | 艺术馆警卫员 | yìshùguǎn jǐngwèiyuán | art gallery guards | Guardians of the Gallery | samples |
| 6856 | wf-2021 E | 自由标记的手牌 | zìyóu biāojì de shǒupái | a freely marked hand of cards | Hand of the Free Marked | samples |
| 6857 | wf-2021 F | 俯瞰岛屿 | fǔkàn dǎoyǔ | looking down on islands | Islands from the Sky | samples |
| 6858 | wf-2021 G | 马赛克搜索 | mǎsàikè sōusuǒ | mosaic search | Mosaic Browsing | samples |
| 6859 | wf-2021 H | 史前程序 | shǐqián chéngxù | prehistoric programs | Prehistoric Programs | samples |
| 6860 | wf-2021 I | 蛛网漫游 | zhūwǎng mànyóu | roaming the spider web | Spider Walk | samples |
| 6861 | wf-2021 J | 分流 | fēnliú | split stream | Splitstream | samples |
| 6862 | wf-2021 K | 带上梗 | dài shàng gěng | bring the meme along (free) | Take On Meme | samples |
| 6863 | wf-2021 L | 我在哪儿？ | wǒ zài nǎr? | where am I? | Where Am I? | samples |
| 6928 | wf-2022 W, wf-2023 A | 斯芬克斯的谜语 | Sīfēnkèsī de míyǔ | riddle of the Sphinx | Riddle of the Sphinx | PDF (interactive) |
| 6929 | wf-2023 B | 日程 | rìchéng | schedule | Schedule | samples |
| 6930 | wf-2022 V, wf-2023 C | 三种骰子 | sān zhǒng tóuzi | three kinds of dice | Three Kinds of Dice | samples |
| 6931 | wf-2022 T, wf-2023 D | Carl 的假期 | Carl de jiàqī | Carl's vacation | Carl's Vacation | samples |
| 6932 | wf-2023 E | 一个递推问题 | yí ge dìtuī wèntí | a recurrence problem | A Recurring Problem | samples |
| 6933 | wf-2023 F | 倾斜方块 | qīngxié fāngkuài | tilting tiles | Tilting Tiles | samples |
| 6934 | wf-2022 P, wf-2023 G | 变成红灯 | biànchéng hóngdēng | turning into a red light | Turning Red | samples |
| 6935 | wf-2023 H | 时差 | shíchā | jet lag (lit. time difference) | Jet Lag | samples |
| 6936 | wf-2023 I | 未来水世界 | wèilái shuǐ shìjiè | future water world (the film's Chinese title) | Waterworld | samples |
| 6937 | wf-2022 S, wf-2023 J | 过桥 | guò qiáo | crossing the bridge | Bridging the Gap | samples |
| 6938 | wf-2023 K | 骰子已被掷下 | tóuzi yǐ bèi zhìxià | the die has been cast | Alea Iacta Est | samples |
| 6939 | wf-2022 Q | 移动集装箱 | yídòng jízhuāngxiāng | moving containers | Doing the Container Shuffle | samples |
| 6940 | wf-2022 R | 动物园管理 | dòngwùyuán guǎnlǐ | zoo management | Zoo Management | samples |
| 6941 | wf-2022 U | 玩具火车轨道 | wánjù huǒchē guǐdào | toy train tracks | Toy Train Tracks | samples |
| 6942 | wf-2022 X | Quartets | — | — | Quartets | samples |
| 6943 | wf-2022 Y | 压缩 | yāsuō | compression | Compression | samples |
| 6944 | wf-2022 Z | 考古复原 | kǎogǔ fùyuán | archaeological restoration | Archaeological Recovery | samples |
| 6971 | wf-2024 (no letter) | 广告牌 | guǎnggàopái | billboards | Billboards | samples |
| 6972 | wf-2024 B | 宾果游戏的胜利！ | bīnguǒ yóuxì de shènglì! | a bingo win! | Bingo for the Win! | samples |
| 6973 | wf-2024 C | 公民身份 | gōngmín shēnfèn | citizenship | Citizenship | samples |
| 6974 | wf-2024 D | 双人马背摔跤 | shuāngrén mǎbèi shuāijiāo | doubles horseback wrestling | Doubles Horseback Wrestling | samples |
| 6975 | wf-2024 E | 翻转集装箱 | fānzhuǎn jízhuāngxiāng | flipping container | Flipping Container | samples |
| 6976 | wf-2024 F | 友好竞争 | yǒuhǎo jìngzhēng | friendly competition | Friendly Rivalry | samples |
| 6977 | wf-2024 (no letter) | 幼儿园 | yòu'éryuán | kindergarten | Kindergarten | samples |
| 6978 | wf-2024 H | 麦克斯韦妖 | Màikèsīwéi yāo | Maxwell's demon | Maxwell's Demon | samples |
| 6979 | wf-2024 I | 草原上的加速 | cǎoyuán shàng de jiāsù | speeding up on the steppe | Steppe on It | samples |
| 6980 | wf-2024 J | 丝绸之路……与机器人同行！ | sīchóu zhī lù … yǔ jīqìrén tóngxíng! | the Silk Road ... travelling with robots! | The Silk Road ... with Robots! | samples |
| 6981 | wf-2024 K | 诺伊哈之塔 | Nuòyīhā zhī tǎ | the tower of noiHa | Tower of noiHa | samples |
| 6982 | wf-2024 (no letter) | 我现在在哪里？ | wǒ xiànzài zài nǎlǐ? | where am I now? | Where Am I Now? | PDF |
| 6983 | wf-2025 A | 歪斜的推理 | wāixié de tuīlǐ | skewed reasoning | A-Skew-ed Reasoning | samples |
| 6984 | wf-2025 B | 黑板游戏 | hēibǎn yóuxì | blackboard game | Blackboard Game | samples |
| 6985 | wf-2025 C | 管道新娘 | guǎndào xīnniáng | bride of the pipes | Bride of Pipe Stream | samples |
| 6986 | wf-2025 D | 出故障的漫游车 | chū gùzhàng de mànyóuchē | malfunctioning rover | Buggy Rover | samples |
| 6987 | wf-2025 E | 快递服务 | kuàidì fúwù | delivery service | Delivery Service | samples |
| 6988 | wf-2025 F | 牧猫 | mù māo | herding cats | Herding Cats | samples |
| 6989 | wf-2025 G | 熔岩护城河 | róngyán hùchénghé | lava moat | Lava Moat | samples |
| 6990 | wf-2025 H | 得分值 | défēn zhí | score values | Score Values | samples |
| 6991 | wf-2025 I | 老虎机 | lǎohǔjī | slot machine (lit. tiger machine) | Slot Machine | PDF |
| 6992 | wf-2025 J | 叠杯子 | dié bēizi | stacking cups | Stacking Cups | samples |
| 6993 | wf-2025 K | 藏宝图 | cángbǎotú | treasure map | Treasure Map | samples |
| 6994 | wf-2025 L | 阳光下行走 | yángguāng xià xíngzǒu | walking in the sunshine | Walking on Sunshine | samples |
