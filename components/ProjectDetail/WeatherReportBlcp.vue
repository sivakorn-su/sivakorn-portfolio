<script lang="ts" setup>
import WeatherReportScene from '~/components/ProjectDetail/WeatherReportScene.vue';
import SystemScreens from '~/components/ProjectDetail/SystemScreens.vue';
import ProjectStory from '~/components/ProjectDetail/ProjectStory.vue';
import NextSteps from '~/components/ProjectDetail/NextSteps.vue';
import type {ProjectStory as Story} from '~/types/projectStory';

/**
 * No figures were recorded for this one, so the story says that instead of
 * filling the gap. "Production" and "fixed from user feedback" come from the
 * internship entry on the About page, which describes the same application.
 */

const {tm} = useI18n();

const copy = tm({
  en: {
    title: 'SmartEnvi4U: air quality report for BLCP',
    lead: 'A web page that tells BLCP employees what the air is like around their homes, whether it meets the legal standard, and what to do about it.',
    stack: 'Tech stack',
    layers: ['HTML, for the structure', 'CSS, for the styling', 'JavaScript, for what happens on the page', 'ASP.NET MVC, for the server', 'MSSQL, for the data']
  },
  th: {
    title: 'SmartEnvi4U: รายงานคุณภาพอากาศของ BLCP',
    lead: 'หน้าเว็บที่บอกพนักงาน BLCP ว่าอากาศแถวบ้านเป็นยังไง ผ่านมาตรฐานตามกฎหมายไหม แล้ววันนี้ควรทำตัวยังไง',
    stack: 'เทคโนโลยีที่ใช้',
    layers: ['HTML สำหรับโครงหน้าเว็บ', 'CSS สำหรับหน้าตา', 'JavaScript สำหรับการทำงานบนหน้าเว็บ', 'ASP.NET MVC สำหรับฝั่งเซิร์ฟเวอร์', 'MSSQL สำหรับเก็บข้อมูล']
  }
});

const LAYER_ICONS = ['🎨', '💅', '⚡', '🔷', '💾'];

const story = tm<Story>({
  en: {
    analogy: 'It is a weather forecast for the air you breathe. Instead of only giving a number, it tells you what that number means for your day.',
    problem: 'A dust reading means little by itself. People want to know whether today is within the standard, and whether they should change their plans.',
    does: 'It reports PM2.5 and general air quality, sets them against the standard in environmental law, and shows the health advice for that level. It opens on a phone, a laptop or a desktop.',
    now: 'Finished. I built it during my 2022 internship at BLCP and saw it through to the production server. I have no usage figures for it.',
    done: [
      {did: 'Made two reports, one for PM2.5 dust and one for general air quality.', got: 'Employees go straight to the one they came for.', tech: 'ASP.NET MVC · MSSQL'},
      {did: 'Put health advice beside each level.', got: 'The reader learns what to do, not only what the number is.'},
      {did: 'Made the same page fit a phone, a laptop and a desktop.', got: 'It can be checked from home as easily as from the office.', tech: 'HTML · CSS · JavaScript'},
      {did: 'Took it to the production server, wrote test cases, and fixed what users reported.', got: 'The version people used was shaped by their own feedback.'}
    ],
    trials: [],
    noTrials: 'This was a build project. I have no recorded experiments or before-and-after figures, so there are none to show here. What changed the page was feedback from the people using it.',
    deeper: {
      lead: 'The page is a classic web application: a database keeps the readings, a server turns them into a report, and the browser shows it.',
      terms: [
        {term: 'PM2.5', plain: 'Dust so fine that it can reach deep into the lungs.'},
        {term: 'ASP.NET MVC', plain: 'A Microsoft toolkit for building websites, which keeps data, logic and screens apart.'},
        {term: 'MSSQL', plain: 'Microsoft SQL Server, the database where the readings are kept.'},
        {term: 'Production server', plain: 'The machine that real users reach, as opposed to a test copy.'}
      ]
    },
    nextLead: 'The project is finished. If I picked it up again, this is where I would start.',
    next: [
      {title: 'Count how many people open it, and which report they read', why: 'I have no usage figures, so I cannot say how much it helped.'},
      {title: 'Ask a few readers what they would do after seeing a report', why: 'the point of the page is the advice, and I have not tested whether people understand it.'},
      {title: 'Send a message when the air crosses the standard', why: 'today the reader has to remember to open the page, and a bad day is when that matters most.'}
    ]
  },
  th: {
    analogy: 'เหมือนพยากรณ์อากาศ แต่เป็นอากาศที่เราหายใจ ไม่ได้บอกแค่ตัวเลข แต่บอกว่าตัวเลขนั้นมีผลกับวันนี้ของเรายังไง',
    problem: 'ค่าฝุ่นลอยๆ แทบไม่บอกอะไร คนอยากรู้ว่าวันนี้อยู่ในเกณฑ์ไหม แล้วต้องเปลี่ยนแผนหรือเปล่า',
    does: 'รายงานค่า PM2.5 กับคุณภาพอากาศทั่วไป เทียบกับมาตรฐานตามกฎหมายสิ่งแวดล้อม แล้วแสดงคำแนะนำด้านสุขภาพของระดับนั้น เปิดได้ทั้งมือถือ โน้ตบุ๊ก และเดสก์ท็อป',
    now: 'เสร็จแล้ว ผมทำตอนฝึกงานที่ BLCP ปี 2565 และดูแลจนขึ้น production server แต่ไม่มีตัวเลขว่ามีคนใช้กี่คน',
    done: [
      {did: 'ทำรายงานสองแบบ คือฝุ่น PM2.5 กับคุณภาพอากาศทั่วไป', got: 'พนักงานเข้าไปดูเรื่องที่อยากรู้ได้ตรงๆ', tech: 'ASP.NET MVC · MSSQL'},
      {did: 'วางคำแนะนำด้านสุขภาพไว้ข้างแต่ละระดับ', got: 'คนอ่านรู้ว่าต้องทำอะไร ไม่ใช่รู้แค่ตัวเลข'},
      {did: 'ทำหน้าเดียวให้พอดีทั้งมือถือ โน้ตบุ๊ก และเดสก์ท็อป', got: 'เช็กจากบ้านได้ง่ายเท่ากับเช็กจากที่ทำงาน', tech: 'HTML · CSS · JavaScript'},
      {did: 'เอาขึ้น production server เขียน test case และแก้สิ่งที่ผู้ใช้แจ้งมา', got: 'เวอร์ชันที่คนใช้จริงถูกปรับตามเสียงของคนใช้เอง'}
    ],
    trials: [],
    noTrials: 'งานนี้เป็นงานสร้างระบบ ผมไม่มีบันทึกการทดลองหรือตัวเลขก่อนกับหลัง จึงไม่มีผลให้โชว์ตรงนี้ สิ่งที่ทำให้หน้าเว็บเปลี่ยนคือเสียงจากคนที่ใช้งาน',
    deeper: {
      lead: 'ตัวเว็บเป็นแบบคลาสสิก: ฐานข้อมูลเก็บค่าที่วัดได้ เซิร์ฟเวอร์แปลงเป็นรายงาน แล้วเบราว์เซอร์แสดงผล',
      terms: [
        {term: 'PM2.5', plain: 'ฝุ่นที่ละเอียดมากจนเข้าไปถึงส่วนลึกของปอดได้'},
        {term: 'ASP.NET MVC', plain: 'ชุดเครื่องมือทำเว็บของ Microsoft ที่แยกข้อมูล การทำงาน และหน้าจอออกจากกัน'},
        {term: 'MSSQL', plain: 'Microsoft SQL Server ฐานข้อมูลที่เก็บค่าที่วัดได้'},
        {term: 'Production server', plain: 'เครื่องที่ผู้ใช้จริงเข้าใช้ ไม่ใช่เครื่องสำหรับทดสอบ'}
      ]
    },
    nextLead: 'งานนี้จบไปแล้ว แต่ถ้าได้กลับมาทำต่อ ผมจะเริ่มจากตรงนี้',
    next: [
      {title: 'นับว่ามีคนเปิดดูกี่คน และดูรายงานไหน', why: 'ผมไม่มีข้อมูลการใช้งาน จึงบอกไม่ได้ว่ามันช่วยได้มากแค่ไหน'},
      {title: 'ถามคนอ่านสักกลุ่มว่าดูรายงานแล้วจะทำอะไร', why: 'หัวใจของหน้านี้คือคำแนะนำ แต่ผมยังไม่ได้ทดสอบว่าคนเข้าใจไหม'},
      {title: 'ส่งข้อความเตือนเมื่ออากาศเกินมาตรฐาน', why: 'ตอนนี้คนต้องนึกได้เองว่าต้องเปิดดู ทั้งที่วันอากาศแย่คือวันที่สำคัญที่สุด'}
    ]
  }
});

const screens = import.meta.glob<string>('~/assets/ui/weather-report/*.{png,jpg,jpeg,webp}', {
  eager: true, query: '?url', import: 'default'
})
</script>

<template>
  <ReadingProgress/>
  <div class="px-4 sm:px-6 lg:px-8 max-w-4xl mx-auto pt-24 pb-12 lg:pb-24">
    <img v-reveal:wipe="{ duration: 1.1 }" alt="BLCP" class="on-paper w-full mb-10" src="/my-project/BLCP.png">

    <div>
      <h1 v-reveal="{ y: 26 }" class="text-3xl font-bold text-accent mb-4">
        <span aria-hidden="true" class="heading-emoji">🌦️</span> {{ copy.title }}
      </h1>
      <p v-reveal="{ y: 22 }" class="text-lg text-ink-2 leading-relaxed">{{ copy.lead }}</p>

      <ProjectStory :story="story">
        <WeatherReportScene/>
        <SystemScreens :files="screens" slug="weather-report"/>
      </ProjectStory>

      <div v-reveal="{ y: 40 }" class="bg-surface p-6 rounded-lg shadow-md mt-8">
        <h2 class="text-2xl font-semibold mb-6">
          <span aria-hidden="true" class="heading-emoji">⚙️</span> {{ copy.stack }}
        </h2>
        <ul class="space-y-4">
          <li v-for="(layer, i) in copy.layers" :key="layer" class="flex items-center hover:bg-surface-sunken p-2 rounded-md">
            <div aria-hidden="true" class="emoji-wrapper">{{ LAYER_ICONS[i] }}</div>
            <p class="flex-1">{{ layer }}</p>
          </li>
        </ul>
      </div>

      <NextSteps :lead="story.nextLead" :steps="story.next"/>
    </div>
  </div>
</template>

<style scoped>
.emoji-wrapper {
  display: flex;
  justify-content: center;
  align-items: center;
  width: 2.5rem;
  min-width: 2.5rem;
  margin-right: 1rem;
  font-size: 1.25rem;
}

.heading-emoji {
  display: inline-block;
  margin-right: 0.5rem;
}

.flex:hover {
  transform: translateX(5px);
  transition: transform 0.3s ease;
}

h1, h2 {
  letter-spacing: 0.05em;
}
</style>
