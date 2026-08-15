/**
 * Godot 文档跟打练习 —— 数据文件
 *
 * 结构：PARAGRAPHS = [ { title, sentences: [ { en, zh, ipa } ] } ]
 *  - en: 英文原句（含标点）
 *  - zh: 中文语义提示（句意）
 *  - ipa: 单词 -> 音标（美式 IPA）。只列句子中出现的单词；未列出的单词界面自动省略音标。
 *
 * 音标与语义均由 LLM 生成（标准美式 IPA）。共 5 个自然段、20 句。
 * 数据源：Godot Engine 官方文档首页 (docs.godotengine.org/en/stable/) 正文。
 */
const PARAGRAPHS = [
  {
    title: "欢迎页 · Welcome",
    sentences: [
      {
        en: "Welcome to the official documentation of Godot Engine,",
        zh: "欢迎来到 Godot 引擎的官方文档，",
        ipa: {
          "Welcome": "ˈwɛlkəm", "to": "tuː", "the": "ðə", "official": "əˈfɪʃəl",
          "documentation": "ˌdɑːkjəmɛnˈteɪʃən", "of": "əv", "Godot": "ˈɡɑːdoʊ", "Engine": "ˈɛndʒɪn",
        },
      },
      {
        en: "the free and open source community-driven 2D and 3D game engine!",
        zh: "一款免费、开源、由社区驱动的 2D 和 3D 游戏引擎！",
        ipa: {
          "the": "ðə", "free": "friː", "and": "ænd", "open": "ˈoʊpən", "source": "sɔːrs",
          "community-driven": "kəˈmjuːnəti ˈdrɪvən", "2D": "tuː diː", "3D": "θriː diː",
          "game": "ɡeɪm", "engine": "ˈɛndʒɪn",
        },
      },
      {
        en: "If you are new to this documentation,",
        zh: "如果你是这份文档的新手，",
        ipa: {
          "If": "ɪf", "you": "juː", "are": "ɑːr", "new": "nuː", "to": "tuː",
          "this": "ðɪs", "documentation": "ˌdɑːkjəmɛnˈteɪʃən",
        },
      },
      {
        en: "we recommend that you read the introduction page to get an overview of what this documentation has to offer.",
        zh: "我们建议你先阅读入门页面，大致了解这份文档能提供什么。",
        ipa: {
          "we": "wiː", "recommend": "ˌrɛkəˈmɛnd", "that": "ðæt", "you": "juː", "read": "riːd",
          "the": "ðə", "introduction": "ˌɪntrəˈdʌkʃən", "page": "peɪdʒ", "to": "tuː", "get": "ɡɛt",
          "an": "ən", "overview": "ˈoʊvərˌvjuː", "of": "əv", "what": "wʌt", "this": "ðɪs",
          "documentation": "ˌdɑːkjəmɛnˈteɪʃən", "has": "hæz", "offer": "ˈɔːfər",
        },
      },
    ],
  },
  {
    title: "选择入口 · Choose your path",
    sentences: [
      {
        en: "To begin reading the relevant documentation, select the tile that matches your profile:",
        zh: "要开始阅读相关文档，请选择符合你情况的入口卡片：",
        ipa: {
          "To": "tuː", "begin": "bɪˈɡɪn", "reading": "ˈriːdɪŋ", "the": "ðə", "relevant": "ˈrɛləvənt",
          "documentation": "ˌdɑːkjəmɛnˈteɪʃən", "select": "sɪˈlɛkt", "tile": "taɪl", "that": "ðæt",
          "matches": "ˈmætʃɪz", "your": "jʊr", "profile": "ˈproʊfaɪl",
        },
      },
      {
        en: "I've never made a game before, I want to make a game.",
        zh: "我以前从未做过游戏，我想做一款游戏。",
        ipa: {
          "I've": "aɪv", "never": "ˈnɛvər", "made": "meɪd", "a": "ə", "game": "ɡeɪm",
          "before": "bɪˈfɔːr", "I": "aɪ", "want": "wɑːnt", "to": "tuː", "make": "meɪk",
        },
      },
      {
        en: "I know how to make a game, I want to know how to use Godot.",
        zh: "我知道如何做游戏，我想知道如何使用 Godot。",
        ipa: {
          "I": "aɪ", "know": "noʊ", "how": "haʊ", "to": "tuː", "make": "meɪk", "a": "ə",
          "game": "ɡeɪm", "want": "wɑːnt", "use": "juːz", "Godot": "ˈɡɑːdoʊ",
        },
      },
      {
        en: "I know how to use Godot, I want to learn more advanced Godot topics.",
        zh: "我知道如何使用 Godot，我想学习更高级的 Godot 主题。",
        ipa: {
          "I": "aɪ", "know": "noʊ", "how": "haʊ", "to": "tuː", "use": "juːz", "Godot": "ˈɡɑːdoʊ",
          "want": "wɑːnt", "learn": "lɜːrn", "more": "mɔːr", "advanced": "ədˈvænst", "topics": "ˈtɑːpɪks",
        },
      },
      {
        en: "I know how to use Godot, I want to contribute to Godot.",
        zh: "我知道如何使用 Godot，我想为 Godot 做出贡献。",
        ipa: {
          "I": "aɪ", "know": "noʊ", "how": "haʊ", "to": "tuː", "use": "juːz", "Godot": "ˈɡɑːdoʊ",
          "want": "wɑːnt", "contribute": "kənˈtrɪbjuːt",
        },
      },
    ],
  },
  {
    title: "侧边栏与搜索 · Sidebar & Search",
    sentences: [
      {
        en: "You can also use the table of contents in the sidebar to easily access any section of the documentation for your topic of interest.",
        zh: "你还可以使用侧边栏的目录，轻松访问文档中与你感兴趣主题相关的任何章节。",
        ipa: {
          "You": "juː", "can": "kæn", "also": "ˈɔːlsoʊ", "use": "juːz", "the": "ðə",
          "table": "ˈteɪbəl", "of": "əv", "contents": "ˈkɑːntɛnts", "in": "ɪn", "sidebar": "ˈsaɪdbɑːr",
          "to": "tuː", "easily": "ˈiːzəli", "access": "ˈæksɛs", "any": "ˈɛni", "section": "ˈsɛkʃən",
          "documentation": "ˌdɑːkjəmɛnˈteɪʃən", "for": "fɔːr", "your": "jʊr", "topic": "ˈtɑːpɪk",
          "interest": "ˈɪntrəst",
        },
      },
      {
        en: "You can also use the search function in the top-left corner.",
        zh: "你还可以使用左上角的搜索功能。",
        ipa: {
          "You": "juː", "can": "kæn", "also": "ˈɔːlsoʊ", "use": "juːz", "the": "ðə",
          "search": "sɜːrtʃ", "function": "ˈfʌŋkʃən", "in": "ɪn", "top-left": "ˌtɑːpˈlɛft",
          "corner": "ˈkɔːrnər",
        },
      },
    ],
  },
  {
    title: "参与其中 · Get involved",
    sentences: [
      {
        en: "Godot Engine is an open source project developed by a community of volunteers.",
        zh: "Godot 引擎是一个由志愿者社区开发的开源项目。",
        ipa: {
          "Godot": "ˈɡɑːdoʊ", "Engine": "ˈɛndʒɪn", "is": "ɪz", "an": "ən", "open": "ˈoʊpən",
          "source": "sɔːrs", "project": "ˈprɑːdʒɛkt", "developed": "dɪˈvɛləpt", "by": "baɪ",
          "a": "ə", "community": "kəˈmjuːnəti", "of": "əv", "volunteers": "ˌvɑːlənˈtɪrz",
        },
      },
      {
        en: "The documentation team can always use your feedback and help to improve the tutorials and class reference.",
        zh: "文档团队始终需要你的反馈和帮助，来改进教程和类参考。",
        ipa: {
          "The": "ðə", "documentation": "ˌdɑːkjəmɛnˈteɪʃən", "team": "tiːm", "can": "kæn",
          "always": "ˈɔːlweɪz", "use": "juːz", "your": "jʊr", "feedback": "ˈfiːdbæk", "and": "ænd",
          "help": "hɛlp", "to": "tuː", "improve": "ɪmˈpruːv", "the": "ðə", "tutorials": "tuːˈtɔːriəlz",
          "class": "klæs", "reference": "ˈrɛfərəns",
        },
      },
      {
        en: "If you don't understand something, or cannot find what you are looking for in the docs, help us make the documentation better by letting us know!",
        zh: "如果你有不明白的地方，或在文档中找不到想要的内容，请告诉我们，帮我们把文档做得更好！",
        ipa: {
          "If": "ɪf", "you": "juː", "don't": "doʊnt", "understand": "ˌʌndərˈstænd", "something": "ˈsʌmθɪŋ",
          "or": "ɔːr", "cannot": "kænˈɑːt", "find": "faɪnd", "what": "wʌt", "are": "ɑːr",
          "looking": "ˈlʊkɪŋ", "for": "fɔːr", "in": "ɪn", "the": "ðə", "docs": "dɑːks",
          "help": "hɛlp", "us": "ʌs", "make": "meɪk", "documentation": "ˌdɑːkjəmɛnˈteɪʃən",
          "better": "ˈbɛtər", "by": "baɪ", "letting": "ˈlɛtɪŋ", "know": "noʊ",
        },
      },
      {
        en: "Submit an issue or pull request on the GitHub repository, help us translate the documentation into your language, or talk to us on the #documentation channel on the Godot Contributors Chat!",
        zh: "在 GitHub 仓库提交 issue 或 pull request，帮我们把文档翻译成你的语言，或在 Godot 贡献者聊天室的 #documentation 频道与我们交流！",
        ipa: {
          "Submit": "səbˈmɪt", "an": "ən", "issue": "ˈɪʃuː", "or": "ɔːr", "pull": "pʊl",
          "request": "rɪˈkwɛst", "on": "ɑːn", "the": "ðə", "GitHub": "ˈɡɪthʌb", "repository": "rɪˈpɑːzətɔːri",
          "help": "hɛlp", "us": "ʌs", "translate": "trænzˈleɪt", "documentation": "ˌdɑːkjəmɛnˈteɪʃən",
          "into": "ˈɪntuː", "your": "jʊr", "language": "ˈlæŋɡwɪdʒ", "talk": "tɔːk", "to": "tuː",
          "channel": "ˈtʃænəl", "Godot": "ˈɡɑːdoʊ", "Contributors": "kənˈtrɪbjətərz", "Chat": "tʃæt",
        },
      },
    ],
  },
  {
    title: "离线文档 · Offline docs",
    sentences: [
      {
        en: "To browse the documentation offline, you can download an HTML copy (updated every Monday):",
        zh: "要离线浏览文档，你可以下载 HTML 副本（每周一更新）：",
        ipa: {
          "To": "tuː", "browse": "braʊz", "the": "ðə", "documentation": "ˌdɑːkjəmɛnˈteɪʃən",
          "offline": "ˌɔːfˈlaɪn", "you": "juː", "can": "kæn", "download": "ˌdaʊnˈloʊd",
          "an": "ən", "HTML": "eɪtʃ tiː ɛm ɛl", "copy": "ˈkɑːpi", "updated": "ˌʌpˈdeɪtɪd",
          "every": "ˈɛvri", "Monday": "ˈmʌndeɪ",
        },
      },
      {
        en: "stable, latest, 3.6.",
        zh: "稳定版、最新版、3.6 版。",
        ipa: {
          "stable": "ˈsteɪbəl", "latest": "ˈleɪtɪst", "3": "θriː", "6": "sɪks",
        },
      },
      {
        en: "Extract the ZIP archive then open the top-level index.html in a web browser.",
        zh: "解压 ZIP 压缩包，然后在浏览器中打开顶层的 index.html。",
        ipa: {
          "Extract": "ɪkˈstrækt", "the": "ðə", "ZIP": "zɪp", "archive": "ˈɑːrkaɪv", "then": "ðɛn",
          "open": "ˈoʊpən", "top-level": "ˌtɑːpˈlɛvəl", "index": "ˈɪndɛks",
          "html": "eɪtʃ tiː ɛm ɛl", "in": "ɪn", "a": "ə", "web": "wɛb", "browser": "ˈbraʊzər",
        },
      },
      {
        en: "For mobile devices or e-readers, you can also download an ePub copy (updated every Monday):",
        zh: "对于移动设备或电子书阅读器，你还可以下载 ePub 副本（每周一更新）：",
        ipa: {
          "For": "fɔːr", "mobile": "ˈmoʊbəl", "devices": "dɪˈvaɪsɪz", "or": "ɔːr",
          "e-readers": "ˈiːˌriːdərz", "you": "juː", "can": "kæn", "also": "ˈɔːlsoʊ",
          "download": "ˌdaʊnˈloʊd", "an": "ən", "ePub": "ˈiːpʌb", "copy": "ˈkɑːpi",
          "updated": "ˌʌpˈdeɪtɪd", "every": "ˈɛvri", "Monday": "ˈmʌndeɪ",
        },
      },
      {
        en: "Extract the ZIP archive then open the GodotEngine.epub file in an e-book reader application.",
        zh: "解压 ZIP 压缩包，然后在电子书阅读应用中打开 GodotEngine.epub 文件。",
        ipa: {
          "Extract": "ɪkˈstrækt", "the": "ðə", "ZIP": "zɪp", "archive": "ˈɑːrkaɪv", "then": "ðɛn",
          "open": "ˈoʊpən", "GodotEngine": "ˈɡɑːdoʊ ˈɛndʒɪn", "epub": "ˈiːpʌb", "file": "faɪl",
          "in": "ɪn", "an": "ən", "e-book": "ˈiːbʊk", "reader": "ˈriːdər", "application": "ˌæplɪˈkeɪʃən",
        },
      },
    ],
  },
];

/**
 * 词典：当前词释义（LLM 生成，美式）
 * key 统一小写；pos 词性、zh 中文释义。用于「当前单词」词典面板。
 */
const DICT = {
  // ---- 功能词 ----
  "a": { pos: "冠词", zh: "一个；一（不定冠词）" },
  "an": { pos: "冠词", zh: "一个（用于元音开头的词前）" },
  "and": { pos: "连词", zh: "和；并且" },
  "any": { pos: "限定词/代词", zh: "任何；任一" },
  "are": { pos: "动词", zh: "是（be 的复数 / 第二人称现在时）" },
  "by": { pos: "介词", zh: "通过；由……（表方式、施动者）" },
  "can": { pos: "情态动词", zh: "能；可以" },
  "cannot": { pos: "情态动词", zh: "不能；无法" },
  "for": { pos: "介词", zh: "为了；对于；因为" },
  "has": { pos: "动词", zh: "有（have 的第三人称单数）" },
  "how": { pos: "副词", zh: "如何；怎样" },
  "i": { pos: "代词", zh: "我" },
  "if": { pos: "连词", zh: "如果；是否" },
  "in": { pos: "介词", zh: "在……里；在……方面" },
  "into": { pos: "介词", zh: "进入……里；到……内" },
  "is": { pos: "动词", zh: "是（be 的第三人称单数）" },
  "of": { pos: "介词", zh: "……的；属于；关于" },
  "on": { pos: "介词", zh: "在……上；关于；位于" },
  "or": { pos: "连词", zh: "或者；否则" },
  "that": { pos: "连词/代词", zh: "那个；（引导从句）" },
  "the": { pos: "冠词", zh: "这；那（定冠词）" },
  "then": { pos: "副词", zh: "然后；当时" },
  "this": { pos: "限定词/代词", zh: "这个" },
  "to": { pos: "介词", zh: "到；向；（动词不定式标记）" },
  "us": { pos: "代词", zh: "我们（宾格）" },
  "want": { pos: "动词", zh: "想要；希望" },
  "we": { pos: "代词", zh: "我们" },
  "what": { pos: "代词", zh: "什么；……的事物" },
  "you": { pos: "代词", zh: "你；你们" },
  "your": { pos: "限定词", zh: "你的；你们的" },

  // ---- 实词 ----
  "access": { pos: "名词/动词", zh: "访问；获取；入口" },
  "advanced": { pos: "形容词", zh: "高级的；先进的" },
  "also": { pos: "副词", zh: "也；还" },
  "always": { pos: "副词", zh: "总是；始终" },
  "application": { pos: "名词", zh: "应用程序；应用" },
  "archive": { pos: "名词", zh: "存档；压缩包" },
  "before": { pos: "介词/副词", zh: "在……之前；以前" },
  "begin": { pos: "动词", zh: "开始" },
  "better": { pos: "形容词", zh: "更好的（good 的比较级）" },
  "browse": { pos: "动词", zh: "浏览；翻阅" },
  "browser": { pos: "名词", zh: "浏览器" },
  "channel": { pos: "名词", zh: "频道；渠道" },
  "class": { pos: "名词", zh: "类别；类；课程" },
  "community": { pos: "名词", zh: "社区；群体" },
  "community-driven": { pos: "形容词", zh: "社区驱动的" },
  "contents": { pos: "名词", zh: "内容；目录" },
  "contribute": { pos: "动词", zh: "贡献；投稿；促成" },
  "copy": { pos: "名词", zh: "副本；拷贝" },
  "corner": { pos: "名词", zh: "角落；拐角" },
  "developed": { pos: "动词", zh: "开发；发展（develop 的过去式/分词）" },
  "devices": { pos: "名词", zh: "设备（device 的复数）" },
  "docs": { pos: "名词", zh: "文档（documents 的缩写）" },
  "documentation": { pos: "名词", zh: "文档；文档资料" },
  "don't": { pos: "缩约", zh: "不（do not 的缩写）" },
  "download": { pos: "动词/名词", zh: "下载" },
  "e-book": { pos: "名词", zh: "电子书" },
  "e-readers": { pos: "名词", zh: "电子书阅读器（e-reader 的复数）" },
  "easily": { pos: "副词", zh: "容易地；轻松地" },
  "engine": { pos: "名词", zh: "引擎；发动机" },
  "epub": { pos: "名词", zh: "EPUB 电子书格式（文件）" },
  "every": { pos: "限定词", zh: "每个；每隔" },
  "extract": { pos: "动词", zh: "提取；解压" },
  "feedback": { pos: "名词", zh: "反馈；意见" },
  "file": { pos: "名词", zh: "文件" },
  "find": { pos: "动词", zh: "找到；发现" },
  "free": { pos: "形容词", zh: "免费的；自由的" },
  "function": { pos: "名词", zh: "功能；函数" },
  "game": { pos: "名词", zh: "游戏" },
  "get": { pos: "动词", zh: "获得；得到" },
  "help": { pos: "名词/动词", zh: "帮助；协助" },
  "html": { pos: "名词", zh: "HTML 超文本标记语言（文件）" },
  "improve": { pos: "动词", zh: "改进；改善" },
  "index": { pos: "名词", zh: "索引；首页；目录" },
  "interest": { pos: "名词", zh: "兴趣；利益" },
  "introduction": { pos: "名词", zh: "引言；入门；介绍" },
  "issue": { pos: "名词", zh: "问题；议题" },
  "know": { pos: "动词", zh: "知道；了解" },
  "language": { pos: "名词", zh: "语言" },
  "latest": { pos: "形容词", zh: "最新的" },
  "learn": { pos: "动词", zh: "学习；学会" },
  "letting": { pos: "动词", zh: "让；允许（let 的现在分词）" },
  "looking": { pos: "动词", zh: "寻找；看（look 的现在分词）" },
  "made": { pos: "动词", zh: "制作；做（make 的过去式）" },
  "make": { pos: "动词", zh: "制作；做" },
  "matches": { pos: "动词", zh: "匹配；相配（match 的第三人称单数）" },
  "mobile": { pos: "形容词", zh: "移动的；便携的" },
  "more": { pos: "副词", zh: "更；更多" },
  "never": { pos: "副词", zh: "从不；从未" },
  "new": { pos: "形容词", zh: "新的" },
  "offer": { pos: "动词/名词", zh: "提供；给予；报价" },
  "official": { pos: "形容词", zh: "官方的；正式的" },
  "offline": { pos: "副词/形容词", zh: "离线地；离线的" },
  "open": { pos: "形容词/动词", zh: "开源的；开放的；打开" },
  "overview": { pos: "名词", zh: "概述；概览" },
  "page": { pos: "名词", zh: "页面；页" },
  "profile": { pos: "名词", zh: "概况；档案；画像" },
  "project": { pos: "名词", zh: "项目；工程" },
  "pull": { pos: "名词/动词", zh: "拉；拉取（pull request 拉取请求）" },
  "read": { pos: "动词", zh: "阅读；读懂" },
  "reader": { pos: "名词", zh: "阅读器；读者" },
  "reading": { pos: "动词", zh: "阅读（read 的现在分词）" },
  "recommend": { pos: "动词", zh: "推荐；建议" },
  "reference": { pos: "名词", zh: "参考；参考文献" },
  "relevant": { pos: "形容词", zh: "相关的；切题的" },
  "repository": { pos: "名词", zh: "仓库；存储库" },
  "request": { pos: "名词/动词", zh: "请求；要求" },
  "search": { pos: "名词/动词", zh: "搜索；查找" },
  "section": { pos: "名词", zh: "章节；部分" },
  "select": { pos: "动词", zh: "选择" },
  "sidebar": { pos: "名词", zh: "侧边栏" },
  "something": { pos: "代词", zh: "某事；某物" },
  "source": { pos: "名词", zh: "来源；源代码" },
  "stable": { pos: "形容词", zh: "稳定的" },
  "submit": { pos: "动词", zh: "提交" },
  "table": { pos: "名词", zh: "表格；目录表" },
  "talk": { pos: "动词/名词", zh: "交谈；谈话" },
  "team": { pos: "名词", zh: "团队" },
  "tile": { pos: "名词", zh: "磁贴；瓦片" },
  "topic": { pos: "名词", zh: "主题；话题" },
  "topics": { pos: "名词", zh: "主题（topic 的复数）" },
  "top-left": { pos: "形容词", zh: "左上角的" },
  "top-level": { pos: "形容词", zh: "顶层的；顶级的" },
  "translate": { pos: "动词", zh: "翻译" },
  "tutorials": { pos: "名词", zh: "教程（tutorial 的复数）" },
  "understand": { pos: "动词", zh: "理解；明白" },
  "updated": { pos: "形容词", zh: "更新的（update 的过去分词）" },
  "use": { pos: "动词/名词", zh: "使用；用途" },
  "volunteers": { pos: "名词", zh: "志愿者（volunteer 的复数）" },
  "web": { pos: "名词", zh: "网络；网页（万维网）" },
  "welcome": { pos: "动词/感叹词", zh: "欢迎" },

  // ---- 专名 / 特殊词 ----
  "2d": { pos: "形容词", zh: "二维的（2D）" },
  "3d": { pos: "形容词", zh: "三维的（3D）" },
  "3": { pos: "数词", zh: "三" },
  "6": { pos: "数词", zh: "六" },
  "i've": { pos: "缩约", zh: "我已（I have 的缩写）" },
  "monday": { pos: "名词", zh: "星期一" },
  "chat": { pos: "名词/动词", zh: "聊天；（专名）Godot 贡献者聊天室" },
  "contributors": { pos: "名词", zh: "贡献者（contributor 的复数）" },
  "github": { pos: "专有名词", zh: "GitHub：全球最大的代码托管平台" },
  "godot": { pos: "专有名词", zh: "Godot：免费开源的 2D/3D 游戏引擎（本项目主角）" },
  "godotengine": { pos: "专有名词", zh: "Godot Engine：Godot 引擎（产品全名）" },
  "zip": { pos: "名词", zh: "ZIP 压缩格式；压缩包" },
};
