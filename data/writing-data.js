// 考研英语（二）近五年写作真题题库（2022–2026 · Part A 小作文 + Part B 图表大作文）
// 单一数据源：同时兼容 file:// 本地双击与 HTTPS / PWA / 单文件离线打包
window.WRITING_DATA = {
  SHEET_LINES: 24,
  RUBRICS: {
    partA: {
      total: '10 分（考研英语二 Part A 应用文五档评分）',
      bands: [
        { range: '9–10 分（第五档）', desc: '很好地完成了试题规定的任务：包含所有内容要点；使用丰富的语法结构和词汇；语言自然流畅，语法错误极少；有效地采用了多种衔接手段，文字连贯，层次清晰；格式与语域恰当。' },
        { range: '7–8 分（第四档）', desc: '较好地完成了试题规定的任务：包含所有内容要点，允许漏掉一两个次重点；使用较丰富的语法结构和词汇；语言基本准确，只在试图使用较复杂结构或较高级词汇时才有个别错误；格式与语域较恰当。' },
        { range: '5–6 分（第三档）', desc: '基本完成了试题规定的任务：虽漏掉一些内容，但包含多数内容要点；应用的语法结构和词汇能满足任务需要；有一些语法及词汇错误，但不影响理解；基本采用简单衔接手段。' },
        { range: '3–4 分（第二档）', desc: '未能按要求完成试题规定的任务：漏掉或未能有效阐述一些内容要点，写了一些无关内容；语法结构单调、词汇有限；错误较多，影响读者对内容的理解；格式与语域不够恰当。' },
        { range: '1–2 分（第一档）', desc: '未完成试题规定的任务：明显遗漏主要内容，语言错误严重，影响理解；字数严重不足（少于规定字数较多）。' }
      ],
      dimensions: [
        '内容完整性与审题（35%）：称呼、署名（固定用 Li Ming，不写本人姓名）、两个规定要点是否全部覆盖且展开具体。',
        '语域与格式规范（20%）：Email 书信格式是否规范，语气是否符合收信人身份（朋友/同伴/留学生）。',
        '语言准确性与丰富度（30%）：语法、拼写、搭配是否正确，句式与用词是否地道自然。',
        '逻辑衔接与字数控制（15%）：段落结构是否清晰，篇幅是否接近 100 词（85–130 词最佳）。'
      ]
    },
    partB: {
      total: '15 分（考研英语二 Part B 图表作文五档评分）',
      bands: [
        { range: '13–15 分（第五档）', desc: '很好地完成了试题规定的任务：包含图表全部核心信息与评论要点；使用丰富的语法结构和词汇；语言自然流畅，语法错误极少；有效地采用多种衔接手段，文章结构清晰、论证充分。' },
        { range: '10–12 分（第四档）', desc: '较好地完成了试题规定的任务：准确概括图表主要趋势/对比并给出合理评论；语法结构和词汇较丰富，语言基本准确，仅在较复杂表达处有个别错误；层次较清晰。' },
        { range: '7–9 分（第三档）', desc: '基本完成了试题规定的任务：能描述图表主要信息并作一定评论，但数据解读不够精准或论证偏单薄；语法及词汇能满足基本表达，存在若干错误但不影响主旨理解。' },
        { range: '4–6 分（第二档）', desc: '未能按要求完成试题规定的任务：图表关键信息漏报/误读，或评论跑题空洞；语法结构单调、词汇匮乏，错误较多且影响理解。' },
        { range: '1–3 分（第一档）', desc: '未完成试题规定的任务：严重偏题、内容支离破碎、语言错误极多或字数严重不足。' }
      ],
      dimensions: [
        '图表解读准确度（30%）：是否准确概括图表主题、核心数据/趋势或极值对比，无数据误读。',
        '原因分析与评论深度（30%）：原因归因或观点评论是否紧扣图表主题、逻辑合理、有说服力。',
        '语言准确性与句式多样性（25%）：语法、时态、拼写、主谓一致是否准确，词汇与句式是否丰富避免重复。',
        '篇章结构与字数控制（15%）：三段式（描述图表 → 原因/分析 → 总结/展望）是否匀称连贯，篇幅是否达到 150 词以上（140–200 词最佳）。'
      ]
    }
  },
  EXAMS: [
    {
      year: 2026,
      partA: {
        id: 'w2026_a',
        year: 2026,
        part: 'A',
        qnum: '47.',
        section: 'Section IV Writing   Part A',
        title: '回复 Jack 家庭中国行旅行视频',
        type: '感受反馈 + 询问细节（Email）',
        points: 10,
        targetWords: 100,
        minGood: 85,
        maxGood: 130,
        recommendedMin: 15,
        directions: 'Suppose your friend Jack has shared with you a video of his family’s travel in China. Write an email to tell him',
        bullets: [
          '1) how you feel about the video, and',
          '2) your wish to learn more about their travel.'
        ],
        footerNote: 'Write your answer in about 100 words on the ANSWER SHEET. Do not use your own name in your email. Use “Li Ming” instead. (10 points)',
        sample: [
          'Dear Jack,',
          'I hope everything is going well with you. Thank you so much for sharing the wonderful video of your family’s trip in China.',
          'I really enjoyed watching it from start to finish. The video is full of warm moments, especially the scenes where your family tried local food and visited historic places. Seeing how much fun you all had made me feel happy and proud of my country.',
          'Since the video was quite short, I would love to learn more about your travel. Which city impressed your family the most, and what was your favorite dish along the way? If you have more photos or stories, please share them with me whenever you are free.',
          'I look forward to your reply.',
          'Best regards,\nLi Ming'
        ]
      },
      partB: {
        id: 'w2026_b',
        year: 2026,
        part: 'B',
        qnum: '48.',
        section: 'Section IV Writing   Part B',
        title: '某项关于儿童户外活动看法的调查',
        type: '柱状图（静态占比对比）',
        points: 15,
        targetWords: 150,
        minGood: 140,
        maxGood: 200,
        recommendedMin: 30,
        directions: 'Write an essay based on the chart below. In your essay, you should',
        bullets: [
          '1) describe and interpret the chart, and',
          '2) give your comments.'
        ],
        footerNote: 'Write your answer in about 150 words on the ANSWER SHEET. (15 points)',
        chart: './images/writing/w2026_b.png',
        chartTitle: '某项关于儿童户外活动看法的调查',
        chartSummary: '图表标题：某项关于儿童户外活动看法的调查（柱状图）。具体数据：满足好奇心 54.60%，促进观察力 54.50%，强身健体 37.20%，增强亲子互动 33.20%。',
        sample: [
          'The column chart clearly illustrates the results of a survey on people’s views regarding the benefits of children’s outdoor activities. According to the statistics, satisfying curiosity and enhancing observation ability top the list, accounting for 54.6% and 54.5% respectively. Meanwhile, building physical fitness and strengthening parent-child interaction also garner notable attention, at 37.2% and 33.2%.',
          'The chart indicates that the public widely recognizes the crucial role of outdoor activities in children’s cognitive and physical development. Nowadays, an increasing number of children are confined to indoor spaces and electronic screens, which explains why parents value nature as an ideal classroom to stimulate curiosity and observation. Furthermore, compared with indoor study, outdoor exploration naturally encourages physical exercise and creates valuable opportunities for family bonding.',
          'Based on the above analysis, we can safely conclude that outdoor activities are indispensable for children’s holistic growth. Therefore, parents should set aside more time to accompany their kids outdoors while communities provide safer recreational facilities. Only if children embrace nature can they achieve well-rounded development.'
        ]
      }
    },
    {
      year: 2025,
      partA: {
        id: 'w2025_a',
        year: 2025,
        part: 'A',
        qnum: '47.',
        section: 'Section III Writing   Part A',
        title: '中国经典小说短剧介绍与邀请',
        type: '介绍信 + 邀请信（Email）',
        points: 10,
        targetWords: 100,
        minGood: 85,
        maxGood: 130,
        recommendedMin: 15,
        directions: 'Suppose you are planning a short play based on a classic Chinese novel. Write your friend John an email to',
        bullets: [
          '1) introduce the play, and',
          '2) invite him to take part in it.'
        ],
        footerNote: 'Write your answer in about 100 words on the ANSWER SHEET. Do not sign your own name in your email; use "Li Ming" instead. (10 points)',
        sample: [
          'Dear John,',
          'How is everything going? Knowing that you have a keen interest in Chinese literature, I am writing to tell you about a short play I am planning and sincerely invite you to take part in it.',
          'The play is adapted from Journey to the West, one of the most beloved classic Chinese novels. Focusing on a famous episode of courage, friendship, and perseverance, it blends vivid characters with lively dialogue so that audiences can easily appreciate traditional Chinese culture. We plan to rehearse twice a week and stage it at our campus auditorium next month.',
          'I would be thrilled if you could join our cast or help with the English subtitles. Please let me know your thoughts at your earliest convenience.',
          'Best regards,\nLi Ming'
        ],
        sampleNote: '注：原 PDF 第 29 页所附 2025 小作文范文误将收信人写为 Barbara 且偏题至旅游推荐《白蛇传》，此处已按 2025 真题题干（写给 John、介绍中国经典小说改编短剧并邀请参演）修订为紧扣要点的规范范文。'
      },
      partB: {
        id: 'w2025_b',
        year: 2025,
        part: 'B',
        qnum: '48.',
        section: 'Section III Writing   Part B',
        title: '某社区老年人主要日常休闲活动调查',
        type: '柱状图（静态占比对比）',
        points: 15,
        targetWords: 150,
        minGood: 140,
        maxGood: 200,
        recommendedMin: 30,
        directions: 'Write an essay based on the chart below. In your essay, you should',
        bullets: [
          '1) describe and interpret the chart, and',
          '2) give your comments.'
        ],
        footerNote: 'Write your answer in about 150 words on the ANSWER SHEET. (15 points)',
        chart: './images/writing/w2025_b.png',
        chartTitle: '某社区老年人主要日常休闲活动调查',
        chartSummary: '图表标题：某社区老年人主要日常休闲活动调查（柱状图，多选占比）。具体数据：看电视 90.8%，散步 68.3%，养花 34.7%，阅读 31.8%，下棋 18.4%。',
        sample: [
          'The bar chart above presents statistics on the main types of daily recreational activities undertaken by senior citizens in a certain community. Among the five activities listed, watching TV ranks first, with 90.8% of the elderly choosing it. Taking a walk comes second, accounting for 68.3%. Growing flowers and reading are also relatively popular, with 34.7% and 31.8% of respondents engaging in these activities, respectively. Playing Chinese chess is the least favored, chosen by only 18.4%.',
          'This phenomenon can be attributed to several reasons. First of all, the declining physical condition of many older individuals makes it preferable for them to engage in passive and relaxing activities, such as watching television at home. In addition, with growing awareness of the importance of maintaining a healthy lifestyle, an increasing number of elderly people have recognized the benefits of simple physical exercises, such as walking in parks or around their residential areas. These activities are not only easy to carry out but also effective in promoting physical and mental well-being.',
          'It is sincerely hoped that more diverse and accessible recreational activities will be developed for the elderly. With proper support and community involvement, they can enjoy a more enriching later life and serve as positive examples for younger generations in pursuing a balanced and joyful lifestyle.'
        ]
      }
    },
    {
      year: 2024,
      partA: {
        id: 'w2024_a',
        year: 2024,
        part: 'A',
        qnum: '47.',
        section: 'Section III Writing   Part A',
        title: '古镇老屋保护调研计划与征求意见',
        type: '计划告知 + 征求意见信（Email）',
        points: 10,
        targetWords: 100,
        minGood: 85,
        maxGood: 130,
        recommendedMin: 15,
        directions: 'Suppose you and Jack are going to do a survey on the protection of old houses in an ancient town. Write him an email to',
        bullets: [
          '1) Put forward your plan, and',
          '2) ask for opinion.'
        ],
        footerNote: 'You should write about 100 words on the ANSWER SHEET. Do not use your own name. Use "Li Ming" instead. Do not write your address. (10 points)',
        sample: [
          'Dear Jack,',
          'I hope this email finds you well. I am writing to discuss our upcoming survey on the preservation of old houses in Phoenix Ancient Town of Hunan Province.',
          'Here is my draft plan. First, we can start by identifying key historic houses and then interview local residents and experts about their views on preservation. Second, it might be a good idea to review any existing policies and their effectiveness, which would be beneficial for our subsequent work on writing papers. I also suggest that we conduct a questionnaire to collect a broader perspective from the community.',
          'Could you please share your thoughts on this approach? If you have made your own plan, any suggestions or additions would be greatly appreciated.',
          'I look forward to your ideas.',
          'Best regards,\nLi Ming'
        ]
      },
      partB: {
        id: 'w2024_b',
        year: 2024,
        part: 'B',
        qnum: '48.',
        section: 'Section III Writing   Part B',
        title: '某高校实践活动课学生主要收获调查',
        type: '横向条形图（静态占比对比）',
        points: 15,
        targetWords: 150,
        minGood: 140,
        maxGood: 200,
        recommendedMin: 30,
        directions: 'Write an essay based on the following chart, in which you should,',
        bullets: [
          '1) describe the chart, and',
          '2) give your comments.'
        ],
        footerNote: 'You should write at least 150 words. Write your essay on the ANSWER SHEET. (15 points)',
        chart: './images/writing/w2024_b.png',
        chartTitle: '某高校实践活动课学生主要收获调查(%)',
        chartSummary: '图表标题：某高校实践活动课学生主要收获调查（%）（横向条形图）。具体数据：学习了相关知识 91.3%，提高动手能力 84.8%，感到心情舒畅 54.4%，增强了合作技能 32.6%。',
        sample: [
          'Reflected in the bar chart above are the statistics of the major benefits that the students of a certain university gain from the lessons from practical activities. Among all the four improvements included in the survey, acquiring relevant knowledge outruns the others, with 91.3%. Enhancing practical abilities comes as the runner-up at 84.8%, followed by feeling pleasure, which accounts for 54.4%. Increasing cooperative skills ranks last, making up 32.6%.',
          'What accounts for such a result? For one thing, such courses render it possible for these young learners to know that there is very useful expertise which is usually absent from their textbooks, and to obtain precious opportunities to put what they learn into practice. On the other hand, owing to the fast pace of life and the high demands of the university and the family, these college students attach more importance to seeking some fun and relieving the pressure accumulated in their daily life, which could be largely achieved by using more hands than brains in these specially-designed classes.',
          'It is my sincere hope that more diversified and customized practical activities can be developed and included in the college curriculum so that college students can graduate as both intellectually- and practically-qualified candidates of our society.'
        ]
      }
    },
    {
      year: 2023,
      partA: {
        id: 'w2023_a',
        year: 2023,
        part: 'A',
        qnum: '47.',
        section: 'Section III Writing   Part A',
        title: '艺术展与机器人展二选一建议信',
        type: '建议信 / 推荐信（Email）',
        points: 10,
        targetWords: 100,
        minGood: 85,
        maxGood: 130,
        recommendedMin: 15,
        directions: 'An art exhibition and a robot show are to be held on Sunday, and your friend David asks you which one he should go to. Write him an email to',
        bullets: [
          '1) make a suggestion, and',
          '2) give your reason(s).'
        ],
        footerNote: 'Write your answer in about 100 words on the ANSWER SHEET. Do not use your own name in your email. Use "Li Ming" instead. (10 points)',
        sample: [
          'Dear David,',
          'I hope this email finds you well! In your message, you mentioned being in a dilemma between the Art Exhibition and the Robot Show this Sunday. I am writing to provide a recommendation.',
          'Given your enthusiasm for technology, particularly robotics, I believe the Robot Show would be a better fit for you. Firstly, this unique event, which happens infrequently, presents a fantastic opportunity to witness the latest advancements in robotics. By contrast, Art Exhibitions, though equally enriching, are more commonplace. Secondly, I am confident that this event will offer networking opportunities with individuals who share your passion. Additionally, I have heard that renowned robotics experts will be present and delivering speeches. Their insights are bound to be intriguing and enlightening.',
          'I hope my suggestions assist you in making your decision. I look forward to hearing about your experience.',
          'Best regards,\nLi Ming'
        ]
      },
      partB: {
        id: 'w2023_b',
        year: 2023,
        part: 'B',
        qnum: '48.',
        section: 'Section III Writing   Part B',
        title: '2012—2021 年我国居民健康素养水平',
        type: '折线图（十年动态上升趋势）',
        points: 15,
        targetWords: 150,
        minGood: 140,
        maxGood: 200,
        recommendedMin: 30,
        directions: 'Write an essay based on the chart below. In your writing, you should',
        bullets: [
          '1) interpret the chart, and',
          '2) give your comments.'
        ],
        footerNote: 'You should write about 150 words on the ANSWER SHEET. (15 points)',
        chart: './images/writing/w2023_b.png',
        chartTitle: '2012—2021年我国居民健康素养水平',
        chartSummary: '图表标题：2012—2021年我国居民健康素养水平（折线图）。数据：2012年 8.80%、2013年 9.48%、2014年 9.79%、2015年 10.25%、2016年 11.58%、2017年 14.18%、2018年 17.06%、2019年 19.17%、2020年 23.15%、2021年 25.40%。注：健康素养（health literacy）是指个人获取和理解基本健康信息和服务，并运用这些信息和服务作出正确决策，以维护和促进自身健康的能力。健康素养水平指具备基本健康素养的人在总人群（15—69岁城乡居民）中所占的比例。',
        sample: [
          'The line chart provided offers a detailed depiction of the evolution in the level of health literacy among Chinese residents aged between 15 and 69 from the year 2012 to 2021. The chart clearly illustrates a steady rise in the proportion from 8.80% to 25.40%. The period between 2016 and 2021 is particularly noteworthy, exhibiting the most substantial increase of nearly 14%.',
          'A multitude of factors are believed to contribute to this encouraging phenomenon. Firstly, the notable improvement in the living standards of the Chinese population has led to an increased emphasis on personal health, fostering enhanced health awareness over time. Secondly, the dawn of the information age coupled with the significant development of IT infrastructure has made it possible for Chinese residents to readily access a diverse range of health information online. This availability of information has, in turn, resulted in a natural rise in health literacy levels.',
          'As an observer of this trend, I sincerely express my hope that the collective efforts of both the Chinese government and its people will continue to foster improvements in health literacy, thereby facilitating the enjoyment of a truly high-quality life for all residents.'
        ]
      }
    },
    {
      year: 2022,
      partA: {
        id: 'w2022_a',
        year: 2022,
        part: 'A',
        qnum: '47.',
        section: 'Section III Writing   Part A',
        title: '校园美食节介绍与邀请信',
        type: '介绍信 + 邀请信（Email）',
        points: 10,
        targetWords: 100,
        minGood: 85,
        maxGood: 130,
        recommendedMin: 15,
        directions: 'Suppose you are planning a campus food festival, write an email to international students in your university to',
        bullets: [
          '1) introduce the food festival',
          '2) invite them to participate'
        ],
        footerNote: 'You should write about 100 words on the ANSWER SHEET. (10 points) Do not use your own name. Use "Li Ming" instead.',
        sample: [
          'Dear all,',
          'I hope you are doing great! I am Li Ming, the president of the Students\' Union of our university. Our school is to hold a gourmet festival, and I sincerely invite you to participate in this event. Here are the details:',
          'Time & Place\nThe festival will last from 7 Jan. to 9 Jan., starting at 6 p.m. and ending at 10 p.m. every day. It will be held at the central square of the No.1 Student Accommodation Park, and our association will prepare the stalls and chairs.',
          'Topic & Other details\nThe theme of the festival is "Tastes in Our Childhood", and you can indulge yourself with a variety of gourmet food from different areas in China. In the meantime, we are recruiting some international students who are good at cooking; if you are interested, please give us a reply briefly introducing yourself and the dishes you\'d like to share with us.',
          'Should you have further questions, don\'t hesitate to let me know. I am looking forward to your participation.',
          'Best regards,\nLi Ming'
        ]
      },
      partB: {
        id: 'w2022_b',
        year: 2022,
        part: 'B',
        qnum: '48.',
        section: 'Section III Writing   Part B',
        title: '2018–2020 年我国快递业务量变化情况',
        type: '分组柱状图（双维度动态增长）',
        points: 15,
        targetWords: 150,
        minGood: 140,
        maxGood: 200,
        recommendedMin: 30,
        directions: 'Write an essay based on the chart below. In your writing, you should',
        bullets: [
          '1) interpret the chart and',
          '2) give your comments'
        ],
        footerNote: 'You should write about 150 words on the ANSWER SHEET. (15 points)',
        chart: './images/writing/w2022_b.png',
        chartTitle: '2018-2020 年我国快递业务量变化情况（单位：10亿件）',
        chartSummary: '图表标题：2018-2020 年我国快递业务量变化情况（单位：10亿件，分组柱状图）。具体数据：2018年总体 51（510亿件）、农村 12（120亿件）；2019年总体 64（640亿件）、农村 15（150亿件）；2020年总体 83（830亿件）、农村 30（300亿件）。',
        sample: [
          'The bar chart above explicitly demonstrates the change of the volumes of China\'s delivery business from 2018 to 2020. The three years witnessed an impressive increase in both the total amount across the country and that in the countryside, respectively, from 51 billion to 83 billion and from 12 billion to 30 billion.',
          'We can trace such a phenomenon to a few factors. First and foremost, the improvement of infrastructure, especially in transportation, renders it possible for the Chinese to have easier access to courier service. Furthermore, owing to the pandemic situation, the Chinese citizens attach more importance to self-protection from the virus, preferring a more stay-at-home lifestyle, which could be easily achieved through the fast delivery service.',
          'As far as I am concerned, it is my sincere hope that both the quantity and the quality of delivery business should be raised at the same time, so that consumers can enjoy the convenience without any unnecessary concerns.'
        ]
      }
    }
  ]
};
