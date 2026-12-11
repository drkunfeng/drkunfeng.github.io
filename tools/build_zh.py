#!/usr/bin/env python3
"""Build the Chinese pages in zh/ from the English pages.

Run from the repository root, after any change to the English pages
(and after tools/build_publications.py when the paper list changes):

    python3 tools/build_zh.py

Each English page is copied to zh/ and its text is replaced using the
tables below. If an English sentence is edited, update its entry here too;
the script stops and names any entry it can no longer find, so nothing is
left half-translated without notice. It also adds the 中文 / English switch
to the top bar of both versions.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OPTIONAL = "optional"  # entry for content that may be hidden for now; no error if absent
PAGES = ["index.html", "publications.html", "projects.html", "teaching.html"]

COMMON = [
    ('<html lang="en">', '<html lang="zh-CN">'),
    ('aria-label="Main navigation"', 'aria-label="主导航"'),
    ('aria-label="Kun Feng, home"', 'aria-label="冯坤，首页"'),
    ('>Home</a>', '>首页</a>'),
    ('>Publications</a>', '>论文</a>'),
    ('>Projects</a>', '>项目</a>'),
    ('>Teaching</a>', '>教学</a>'),
    ('>Contact</a>', '>联系</a>'),
    ('© <span id="year">2026</span> Kun Feng', '© <span id="year">2026</span> 冯坤'),
    ('href="assets/', 'href="../assets/'),
    ('href="favicon.svg"', 'href="../favicon.svg"'),
    ('src="favicon.svg"', 'src="../favicon.svg"'),
    ('href="favicon.ico"', 'href="../favicon.ico"'),
    ('href="apple-touch-icon.png"', 'href="../apple-touch-icon.png"'),
]

PER_PAGE = {
    "index.html": [
        ('<title>Kun FENG, PhD, FHEA | Civil Engineering</title>', '<title>冯坤 Kun Feng | 土木工程</title>'),
        ('content="Academic website of Dr Kun Feng, Lecturer in Civil Engineering at Anglia Ruskin University. Research in drive-by structural health monitoring, vehicle–bridge interaction and bridge weigh-in-motion."',
         'content="冯坤（Kun Feng）博士的学术主页。英国安格利亚鲁斯金大学土木工程讲师，研究方向为基于车辆的桥梁健康监测、车桥耦合和桥梁动态称重。"'),
        ('<h1>Kun Feng<span class="post">PhD, FHEA</span></h1>', '<h1>冯坤<span class="post">博士，英国高等教育学会会士</span></h1>'),
        ('<p class="role">Lecturer in Civil Engineering</p>', '<p class="role">土木工程讲师/助理教授，博士生导师</p>'),
        ('<p class="uni">Anglia Ruskin University, Peterborough, United Kingdom</p>', '<p class="uni">英国剑桥郡，安格利亚鲁斯金大学彼得伯勒校区</p>'),
        ('<p class="lede">I study how the vibration of vehicles crossing a bridge can be used to monitor the bridge itself.</p>',
         '<p class="lede">我研究如何利用车辆过桥时的振动来监测桥梁本身。</p>'),
        ('>Read publications</a>', '>查看论文</a>'),
        ('>Email me</a>', '>发邮件给我</a>'),
        ('aria-label="A vehicle crosses a bridge; its axle acceleration, plotted below, grows while it is on the span."',
         'aria-label="车辆驶过桥梁；下方曲线为车轴加速度，车辆在桥上时振幅明显增大。"'),
        ('font-family="Public Sans, sans-serif" font-size="13" fill="#4a6274">bridge span</text>',
         'font-family="Public Sans, PingFang SC, Microsoft YaHei, sans-serif" font-size="13" fill="#4a6274">桥跨</text>'),
        ('font-family="Public Sans, sans-serif" font-size="13" fill="#4a6274">axle acceleration</text>',
         'font-family="Public Sans, PingFang SC, Microsoft YaHei, sans-serif" font-size="13" fill="#4a6274">车轴加速度</text>'),
        ('<span>Drive-by monitoring: the vehicle is the sensor.</span>', '<span>基于车辆的桥梁监测：车辆本身就是传感器。</span>'),
        ('>Replay crossing</button>', '>重新播放</button>'),
        ('<h2>About</h2>', '<h2>简介</h2>'),
        ('<p>I am a Lecturer in Civil Engineering at Anglia Ruskin University and a member of its Centre for Engineering and Architectural Sustainability (CEAS).</p>',
         '<p>我是英国安格利亚鲁斯金大学（Anglia Ruskin University）土木工程讲师/助理教授，也是该校工程与建筑可持续发展中心（CEAS）的成员。</p>'),
        ('<p>I completed my PhD in Civil Engineering at University College Dublin (2018–2022), then worked as a Research Fellow at Queen’s University Belfast (2022–2024) on drive-by bridge monitoring within the EPSRC project Roadmaps to Zero Net Emissions in Urban Public Transport. I joined Anglia Ruskin University in 2024.</p>',
         '<p>我在都柏林大学学院（University College Dublin）获得土木工程博士学位（2018–2022），之后在贝尔法斯特女王大学（Queen’s University Belfast）担任研究员（2022–2024），在英国工程与自然科学研究委员会（EPSRC）项目 Roadmaps to Zero Net Emissions in Urban Public Transport 中从事基于车辆的桥梁监测研究。2024 年加入安格利亚鲁斯金大学。</p>'),
        ('<h2>Research</h2>', '<h2>研究方向</h2>'),
        ('<h3>Drive-by structural health monitoring</h3>', '<h3>基于车辆的桥梁健康监测</h3>'),
        ('<p>Identifying bridge frequencies, damage and support conditions from sensors on passing vehicles instead of on the bridge.</p>',
         '<p>利用过往车辆上的传感器，而不是安装在桥上的传感器，识别桥梁的频率、损伤和支座状态。</p>'),
        ('<h3>Vehicle–bridge interaction</h3>', '<h3>车桥耦合</h3>'),
        ('<p>Modelling and inverse methods that separate vehicle, road profile and bridge contributions in measured responses.</p>',
         '<p>通过建模与反演方法，从实测响应中分离出车辆、路面不平度和桥梁各自的贡献。</p>'),
        ('<h3>Bridge weigh-in-motion</h3>', '<h3>桥梁动态称重</h3>'),
        ('<p>Estimating vehicle weights from bridge responses, and quantifying how uncertain those estimates are.</p>',
         '<p>根据桥梁响应估计车辆重量，并量化这些估计的不确定性。</p>'),
        ('<h2>Recent work</h2>', '<h2>近期工作</h2>'),
        ('<p>My recent papers look at drive-by monitoring of bridge support stiffness, fleet monitoring with operational deflection shapes, and whether bridge weigh-in-motion weights are needed for damage detection.</p>',
         '<p>我最近的论文研究了基于车辆的桥梁支座刚度监测、利用工作挠度形状的车队监测，以及桥梁动态称重得到的车重对损伤识别是否必要。</p>'),
        ('>See all publications</a>', '>查看全部论文</a>'),
        ('<h2>Contact</h2>', '<h2>联系方式</h2>'),
        ('<p class="address">Anglia Ruskin University, Peterborough, United Kingdom</p>', '<p class="address">英国剑桥郡彼得伯勒，安格利亚鲁斯金大学</p>'),
        ('>ARU staff profile</a>', '>ARU 个人主页</a>'),
    ],
    "publications.html": [
        ('<title>Publications | Kun Feng</title>', '<title>论文 | 冯坤</title>'),
        ('content="Publications of Dr Kun Feng indexed in Scopus."', 'content="冯坤（Kun Feng）博士被 Scopus 收录的论文。"'),
        ('<h1>Publications</h1>', '<h1>论文</h1>'),
        ('<p>Journal articles and conference papers on bridge monitoring, vehicle–bridge interaction and bridge weigh-in-motion.</p>',
         '<p>关于桥梁监测、车桥耦合和桥梁动态称重的期刊论文与会议论文。论文标题与期刊名保留英文原文。</p>'),
        ('aria-label="Publication types"', 'aria-label="论文类型"'),
        ('Journal articles <span>', '期刊论文 <span>'),
        ('Conference papers <span>', '会议论文 <span>'),
        ('id="journal-articles">Journal articles <span', 'id="journal-articles">期刊论文 <span'),
        ('id="conference-papers">Conference papers <span', 'id="conference-papers">会议论文 <span'),
        ('My name is in bold. Citation counts are on', '我的名字以粗体标出。引用次数见'),
        ('>Google Scholar</a>.</p>', '>Google Scholar</a>。</p>'),
    ],
    "projects.html": [
        ('<title>Research projects | Kun Feng</title>', '<title>科研项目 | 冯坤</title>'),
        ('content="Research projects of Dr Kun Feng."', 'content="冯坤（Kun Feng）博士的科研项目。"'),
        ('<h1>Research projects</h1>', '<h1>科研项目</h1>'),
        ('<p>Funded projects I have led or worked on, most recent first.</p>', '<p>我主持或参与的科研项目，按时间倒序排列。项目名称保留英文原文。</p>'),
        ('<h2>Funded projects</h2>', '<h2>资助项目</h2>'),
        ('<h2>Other grants</h2>', '<h2>其他资助</h2>'),
        ('<dd>Centre for Engineering and Architectural Sustainability (CEAS), Anglia Ruskin University</dd>',
         '<dd>安格利亚鲁斯金大学工程与建筑可持续发展中心（CEAS）</dd>'),
        ('<dd>UKRI AI Research Resource (AIRR)</dd>', '<dd>英国国家科研与创新署（UKRI）人工智能研究资源（AIRR）</dd>'),
        ('<dd>UKRI EPSRC Prosperity Partnerships, EP/S036695/1</dd>',
         '<dd>英国国家科研与创新署（UKRI）工程与自然科学研究委员会（EPSRC）Prosperity Partnerships，EP/S036695/1</dd>'),
        ('<dd>Science Foundation Ireland (now Research Ireland), US–Ireland R&amp;D Partnership Programme</dd>',
         '<dd>爱尔兰科学基金会（现 Research Ireland），美国–爱尔兰研发合作计划</dd>'),
        ('<dd>UK Research and Innovation (UKRI), through <a', '<dd>英国国家科研与创新署（UKRI），经由 <a'),
        ('<dd>To present research at the Perspectives on the Societal Impact of Digital Twins Conference, Anglia Ruskin University, Cambridge, 29–31 March 2026</dd>',
         '<dd>在安格利亚鲁斯金大学（剑桥）举办的 Perspectives on the Societal Impact of Digital Twins Conference 上报告研究成果，2026 年 3 月 29–31 日</dd>'),
        ('>UKRI Gateway to Research</a>', '>UKRI Gateway to Research 项目页面</a>'),
        ('>Research Ireland awards database</a>', '>Research Ireland 资助数据库</a>'),
        ('>Conference page</a>', '>会议页面</a>'),
        ('<dd>CEAS Internal Seed Funding (QR-funded)</dd>', '<dd>CEAS 内部种子基金（QR 经费）</dd>'),
        ('<dt>Scheme</dt>', '<dt>资助类别</dt>'),
        ('<dd>Co-Investigator</dd>', '<dd>合作研究者（Co-Investigator）</dd>', OPTIONAL),
        ('<dt>Principal Investigator</dt>', '<dt>项目负责人（PI）</dt>', OPTIONAL),
        ('<dd>Faculty of Science and Engineering, Anglia Ruskin University</dd>', '<dd>安格利亚鲁斯金大学理工学院</dd>'),
        ('<dd>Higher Education Innovation Fund (HEIF), External Engagement, Partnership Development and AI Innovation Programme</dd>', '<dd>高等教育创新基金（HEIF）对外合作、伙伴关系发展与人工智能创新计划</dd>'),
        ('<dd>M Group Highways, highway services provider for Peterborough City Council</dd>', '<dd>M Group Highways（彼得伯勒市议会公路服务承包商）</dd>'),
        ('<h3>ARU Learning and Teaching Innovations Fund</h3>', '<h3>安格利亚鲁斯金大学教学创新基金</h3>'),
        ('<dd>Mini lab-based teaching innovation for civil engineering</dd>', '<dd>土木工程小型实验教学创新</dd>'),
        ('<h3>ARU Early Career Researcher Fund</h3>', '<h3>安格利亚鲁斯金大学青年研究人员基金</h3>'),
        ('<h3>QUB Early Career Researcher Fund</h3>', '<h3>贝尔法斯特女王大学青年研究人员基金</h3>'),
        ('<dt>Role</dt>', '<dt>角色</dt>'),
        ('<dt>Institution</dt>', '<dt>单位</dt>'),
        ('<dt>Funder</dt>', '<dt>资助方</dt>'),
        ('<dt>Collaborators</dt>', '<dt>合作者</dt>'),
        ('<dt>Industry partner</dt>', '<dt>企业合作方</dt>'),
        ('<dt>Funding</dt>', '<dt>经费</dt>'),
        ('<dt>Record</dt>', '<dt>项目记录</dt>'),
        ('<dt>Lead applicant</dt>', '<dt>项目负责人</dt>'),
        ('<dt>Purpose</dt>', '<dt>用途</dt>'),
        ('<dt>Event</dt>', '<dt>会议</dt>'),
        ('<dd>Principal Investigator</dd>', '<dd>项目负责人（PI）</dd>'),
        ('<dd>Research Fellow</dd>', '<dd>研究员</dd>'),
        ('<dd>PhD researcher</dd>', '<dd>博士研究生</dd>'),
        ('Assoc Prof Sarinova Simanjuntak', 'Sarinova Simanjuntak 副教授'),
        ('Assoc Prof Maryam Imani', 'Maryam Imani 副教授'),
        ('Assoc Prof Arturo González', 'Arturo González 副教授'),
        ('Dr Yifu Lan', 'Yifu Lan 博士'),
        ('Dr Xinrui Wang', 'Xinrui Wang 博士'),
        ('Liverpool John Moores University', '利物浦约翰摩尔斯大学'),
        ('Prof Yonghong Peng', 'Yonghong Peng 教授'),
        ('Prof Jennifer Schooling', 'Jennifer Schooling 教授'),
        ('Prof Su Taylor', 'Su Taylor 教授'),
        ('Anglia Ruskin University', '安格利亚鲁斯金大学'),
        ('Queen’s University Belfast', '贝尔法斯特女王大学'),
        ('University College Dublin', '都柏林大学学院'),
        ('University of Cambridge', '剑桥大学'),
    ],
    "teaching.html": [
        ('<title>Teaching and service | Kun Feng</title>', '<title>教学与服务 | 冯坤</title>'),
        ('content="Teaching and academic service of Dr Kun Feng."', 'content="冯坤（Kun Feng）博士的教学与学术服务。"'),
        ('<h1>Teaching and service</h1>', '<h1>教学与服务</h1>'),
        ('<p>What I teach at Anglia Ruskin University and how I contribute to the profession.</p>',
         '<p>我在安格利亚鲁斯金大学的教学工作，以及为行业所做的服务。</p>'),
        ('<h2>Teaching</h2>', '<h2>教学</h2>'),
        ('<p>I teach across the core of the civil engineering curriculum:</p>', '<p>我讲授土木工程专业的多门核心课程：</p>'),
        ('<li>Materials</li>', '<li>材料</li>'),
        ('<li>Structures</li>', '<li>结构</li>'),
        ('<li>Construction, site investigation and surveying</li>', '<li>施工、场地勘察与测量</li>'),
        ('<li>Transport</li>', '<li>交通</li>'),
        ('<h2>Service</h2>', '<h2>服务</h2>'),
        ('<h3>IStructE Northern Ireland Young Members Group, committee member</h3>',
         '<h3>英国结构工程师学会（IStructE）北爱尔兰青年会员组委员</h3>'),
        ('<p class="when">Jan 2024 – present</p>', '<p class="when">2024年1月至今</p>'),
        ('<li>Organise monthly lunchtime lectures with speakers from academia and industry.</li>',
         '<li>组织每月午间讲座，邀请学术界和工业界的嘉宾主讲。</li>'),
        ('<li>Support knowledge sharing and networking among early-career structural engineers.</li>',
         '<li>促进青年结构工程师之间的知识分享与交流。</li>'),
        ('<li>Strengthen links between young members and the wider IStructE community.</li>',
         '<li>加强青年会员与 IStructE 整个会员群体之间的联系。</li>'),
    ],
}

MONTHS = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}
EN_MONTHS = ["January", "February", "March", "April", "May", "June", "July",
             "August", "September", "October", "November", "December"]

NAV_LINKS_END = "    </div>\n  </nav>"


def switch(html, link):
    html = re.sub(r'\n      <a class="lang"[^\n]*</a>', "", html)
    return html.replace(NAV_LINKS_END, f"      {link}\n{NAV_LINKS_END}", 1)


def main():
    (ROOT / "zh").mkdir(exist_ok=True)
    missing = []
    for page in PAGES:
        src = ROOT / page
        en = src.read_text(encoding="utf-8")
        en = switch(en, f'<a class="lang" href="zh/{page}" lang="zh-CN" hreflang="zh-CN">中文</a>')
        src.write_text(en, encoding="utf-8")

        zh = en
        for entry in COMMON + PER_PAGE[page]:
            old, new = entry[0], entry[1]
            if old not in zh and len(entry) < 3:
                missing.append(f"{page}: {old[:70]}")
            zh = zh.replace(old, new)
        # Project dates: "Feb 2026" -> "2026年2月"
        zh = re.sub(r'(<p class="proj-date">)([^<]*)(</p>)',
                    lambda m: m.group(1) + re.sub(r"\b([A-Z][a-z]{2}) (\d{4})\b",
                                                  lambda d: f"{d.group(2)}年{MONTHS[d.group(1)]}月",
                                                  m.group(2)) + m.group(3), zh)
        # Publication note written by build_publications.py
        zh = re.sub(r"All (\d+) publications indexed in Scopus, updated (\w+) (\d{4})\. ?",
                    lambda m: f"共 {m.group(1)} 篇 Scopus 收录论文，更新于 {m.group(3)} 年 {EN_MONTHS.index(m.group(2)) + 1} 月。", zh)
        zh = switch(zh, f'<a class="lang" href="../{page}" lang="en" hreflang="en">English</a>')
        (ROOT / "zh" / page).write_text(zh, encoding="utf-8")

    if missing:
        print("Not found (update tools/build_zh.py):", *missing, sep="\n  ")
        sys.exit(1)
    print("Built zh/", ", ".join(PAGES))


if __name__ == "__main__":
    main()
