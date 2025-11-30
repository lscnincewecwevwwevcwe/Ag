const slides = [
`<strong>【团队介绍】</strong> <br>团队致力于开发面向乙烯环氧化生产环氧乙烷场景下，辅助银基催化剂制备配方研发的智能问答系统，融合大语言模型与知识图谱，通过对文献数据与工艺知识的整理与挖掘，为催化剂优化与工艺决策提供智能支持。团队成员来自化学工程与工艺+大数据管理与应用双学士学位、计算机科学与技术专业，专业背景互补，合作氛围活跃而高效。大家在讨论中敢想敢试，在实践中不断调优系统性能，始终保持对前沿技术的敏锐与对工程问题的关注。团队注重严谨、创新与协作，致力于为催化剂制备配方研发与优化提供智能化支持，为绿色化工与产业升级贡献年轻力量。`,
`<strong>【项目背景】</strong> <br>环氧乙烷（EO）是重要的基础化工原料，银基催化剂性能直接决定其生产效率与选择性。本项目以大语言模型和RAG技术为核心，通过文献挖掘与知识图谱构建，系统提取银基催化剂的组分、工艺及性能关系，建立结构化数据库并打造专业智能问答平台。项目旨在提升催化剂设计与工况优化的智能化水平，为环氧乙烯氧化过程实现更高选择性、更低能耗和更绿色的生产路径提供技术支撑。`,
`<strong>【团队指导老师】</strong><br>
&nbsp;&nbsp;&nbsp;&nbsp;许昊翔，北京化工大学化学工程学院教授<br>
&nbsp;&nbsp;&nbsp;&nbsp;李蓝宇，北京化工大学化学工程学院副教授<br>
<strong>【团队成员】</strong><br>
&nbsp;&nbsp;&nbsp;&nbsp;黄米阳、费芸熙、何晶晶、王曦、来一帆，北京化工大学在读本科生`
];

const carouselEl = document.getElementById('carousel');
let currentIndex = 0;
let intervalId = null;

function showSlide(index) {
carouselEl.style.opacity = 0;
setTimeout(() => {
    carouselEl.innerHTML = slides[index];
    carouselEl.style.opacity = 1;
}, 200);
}

function nextSlide() {
currentIndex = (currentIndex + 1) % slides.length;
showSlide(currentIndex);
}

function startAutoPlay() {
intervalId = setInterval(nextSlide, 3500);
}

function stopAutoPlay() {
if (intervalId) clearInterval(intervalId);
}

showSlide(currentIndex);
startAutoPlay();

carouselEl.addEventListener('mouseenter', stopAutoPlay);
carouselEl.addEventListener('mouseleave', startAutoPlay);