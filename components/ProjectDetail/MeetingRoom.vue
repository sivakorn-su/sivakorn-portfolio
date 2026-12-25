<script lang="ts" setup>
// Import Swiper Vue components
import {Swiper, SwiperSlide} from 'swiper/vue';
// Import Swiper styles
import 'swiper/css';
import 'swiper/css/navigation';
import 'swiper/css/pagination';
// Import required Swiper modules
import {Autoplay, EffectCards, Pagination} from 'swiper/modules';
import MeetingRoomScene from '~/components/ProjectDetail/MeetingRoomScene.vue';
import ProjectStory from '~/components/ProjectDetail/ProjectStory.vue';
import NextSteps from '~/components/ProjectDetail/NextSteps.vue';
import type {ProjectStory as Story} from '~/types/projectStory';

// Define props and data if needed
const swiperModules = [Pagination, EffectCards, Autoplay];

// Images data for better maintainability
const userDashboardImages = [
  {
    src: '/my-project/user-dashbord.png',
    alt: 'user-dashboard'
  },
  {
    src: '/my-project/user-booking.png',
    alt: 'user-booking'
  },
  {
    src: '/my-project/calendar.png',
    alt: 'calendar'
  }
];

/**
 * There are no usage figures and no before-and-after count of clashes, so the
 * story gives the aims as aims and says that they were not measured.
 */

const {tm} = useI18n();

const copy = tm({
  en: {
    title: 'Meeting Room Booking System',
    lead: 'A website where staff see which meeting rooms are free, book one and reserve equipment, and administrators look after everything from one place.',
    admin: 'What an administrator sees',
    adminJobs: ['Read the dashboard', 'Manage users', 'Manage bookings', 'Manage equipment', 'See the whole calendar'],
    user: 'What a member of staff sees',
    userJobs: ['See bookings on a calendar', 'Keep their own profile', 'Make a booking', 'Reserve equipment'],
    can: 'They can',
    stack: 'Tech stack',
    layers: ['HTML, for the structure', 'Tailwind CSS, for the styling', 'JavaScript, for what happens on the page', 'PHP, for the server', 'MSSQL, for the data']
  },
  th: {
    title: 'ระบบจองห้องประชุม',
    lead: 'เว็บที่ให้พนักงานดูว่าห้องประชุมไหนว่าง จองห้องและจองอุปกรณ์ และให้แอดมินดูแลทุกอย่างจากที่เดียว',
    admin: 'หน้าที่แอดมินเห็น',
    adminJobs: ['ดูภาพรวมบน dashboard', 'จัดการผู้ใช้', 'จัดการการจอง', 'จัดการอุปกรณ์', 'ดูปฏิทินทั้งหมด'],
    user: 'หน้าที่พนักงานเห็น',
    userJobs: ['ดูการจองบนปฏิทิน', 'แก้ข้อมูลของตัวเอง', 'จองห้อง', 'จองอุปกรณ์'],
    can: 'ทำอะไรได้บ้าง',
    stack: 'เทคโนโลยีที่ใช้',
    layers: ['HTML สำหรับโครงหน้าเว็บ', 'Tailwind CSS สำหรับหน้าตา', 'JavaScript สำหรับการทำงานบนหน้าเว็บ', 'PHP สำหรับฝั่งเซิร์ฟเวอร์', 'MSSQL สำหรับเก็บข้อมูล']
  }
});

const ADMIN_ICONS = ['📊', '👥', '📅', '🔧', '📆'];
const USER_ICONS = ['📅', '👤', '📝', '🔧'];
const LAYER_ICONS = ['🎨', '💅', '⚡', '🛠️', '💾'];

const story = tm<Story>({
  en: {
    analogy: 'It is like booking a cinema seat. You see what is free, you take it, and everyone else can see that it is gone.',
    problem: 'When bookings live in messages and separate lists, nobody is sure which room is free, and two groups can turn up at the same door.',
    does: 'It shows every booking on one calendar. Staff can see which times are taken, then choose a room, a time and how many people are coming. They can reserve equipment too.',
    now: 'Built and finished, with a side for staff and a side for administrators. I have no figures on how much time it saved.',
    done: [
      {did: 'Put every booking on one shared calendar.', got: 'Everyone reads the same answer to "is this room free?".', tech: 'JavaScript · MSSQL'},
      {did: 'Let staff reserve equipment as well as rooms.', got: 'A meeting can be prepared without leaving the site.', tech: 'PHP'},
      {did: 'Built a separate side for administrators.', got: 'People, rooms, equipment and bookings are managed in one place.', tech: 'PHP · MSSQL'}
    ],
    trials: [],
    noTrials: 'This was a build project. The aims were faster booking, fewer clashes and less repeated work. I have no recorded experiments or before-and-after figures, so I cannot show how far it met them.',
    deeper: {
      lead: 'This half shows the real screens from both sides, and the tools the site was built with.',
      terms: [
        {term: 'Dashboard', plain: 'A first page that sums everything up at a glance.'},
        {term: 'PHP', plain: 'The language that runs on the server and decides what to save and what to show.'},
        {term: 'MSSQL', plain: 'Microsoft SQL Server, the database where the bookings are kept.'},
        {term: 'Tailwind CSS', plain: 'A set of ready-made styles used to design the pages.'}
      ]
    },
    nextLead: 'The project is finished. If I picked it up again, this is where I would start.',
    next: [
      {title: 'Count clashes and booking time, before and after', why: 'fewer clashes was the aim, and I have no number that shows it happened.'},
      {title: 'Test two people booking the same room at the same second', why: 'that is the moment a booking system is most likely to fail, and an automatic test would catch it every time.'},
      {title: 'Watch a few people use it for real work', why: 'I would learn where they hesitate, which a list of features cannot tell me.'}
    ]
  },
  th: {
    analogy: 'เหมือนจองที่นั่งในโรงหนัง เห็นว่าที่ไหนว่าง กดจอง แล้วคนอื่นก็เห็นว่าที่นั้นไม่ว่างแล้ว',
    problem: 'ถ้าการจองอยู่ในแชทบ้าง ในตารางคนละไฟล์บ้าง ก็ไม่มีใครแน่ใจว่าห้องไหนว่าง แล้วสองกลุ่มก็อาจมาเจอกันหน้าห้องเดียวกัน',
    does: 'แสดงทุกการจองบนปฏิทินเดียว พนักงานเห็นว่าช่วงไหนไม่ว่าง แล้วเลือกห้อง เวลา และจำนวนคน จองอุปกรณ์ก็ได้ด้วย',
    now: 'ทำเสร็จแล้ว มีทั้งฝั่งพนักงานและฝั่งแอดมิน แต่ผมไม่มีตัวเลขว่าประหยัดเวลาไปได้แค่ไหน',
    done: [
      {did: 'เอาทุกการจองมาไว้บนปฏิทินเดียวกัน', got: 'ถามว่า "ห้องนี้ว่างไหม" แล้วทุกคนได้คำตอบเดียวกัน', tech: 'JavaScript · MSSQL'},
      {did: 'ให้จองอุปกรณ์ได้ นอกจากจองห้อง', got: 'เตรียมการประชุมได้จากเว็บเดียว', tech: 'PHP'},
      {did: 'แยกฝั่งแอดมินออกมาต่างหาก', got: 'จัดการคน ห้อง อุปกรณ์ และการจองได้จากที่เดียว', tech: 'PHP · MSSQL'}
    ],
    trials: [],
    noTrials: 'งานนี้เป็นงานสร้างระบบ เป้าหมายคือจองเร็วขึ้น จองชนกันน้อยลง และทำงานซ้ำน้อยลง แต่ผมไม่มีบันทึกการทดลองหรือตัวเลขก่อนกับหลัง จึงบอกไม่ได้ว่าทำได้ตามเป้าแค่ไหน',
    deeper: {
      lead: 'ครึ่งนี้โชว์หน้าจอจริงของทั้งสองฝั่ง และบอกว่าสร้างเว็บนี้ด้วยอะไร',
      terms: [
        {term: 'Dashboard', plain: 'หน้าแรกที่สรุปทุกอย่างให้เห็นในแวบเดียว'},
        {term: 'PHP', plain: 'ภาษาที่ทำงานบนเซิร์ฟเวอร์ คอยตัดสินว่าจะเก็บอะไรและแสดงอะไร'},
        {term: 'MSSQL', plain: 'Microsoft SQL Server ฐานข้อมูลที่เก็บการจอง'},
        {term: 'Tailwind CSS', plain: 'ชุดสไตล์สำเร็จรูปที่ใช้ออกแบบหน้าเว็บ'}
      ]
    },
    nextLead: 'งานนี้จบไปแล้ว แต่ถ้าได้กลับมาทำต่อ ผมจะเริ่มจากตรงนี้',
    next: [
      {title: 'นับการจองชนกันและเวลาที่ใช้จอง ก่อนกับหลัง', why: 'เป้าหมายคือชนกันน้อยลง แต่ผมไม่มีตัวเลขที่บอกว่ามันเกิดขึ้นจริง'},
      {title: 'ทดสอบสองคนกดจองห้องเดียวกันในวินาทีเดียวกัน', why: 'เป็นจังหวะที่ระบบจองพลาดง่ายที่สุด ถ้ามี test อัตโนมัติจะจับได้ทุกครั้ง'},
      {title: 'นั่งดูคนใช้งานจริงสักสองสามคน', why: 'จะได้รู้ว่าเขาติดตรงไหน ซึ่งรายการฟีเจอร์บอกไม่ได้'}
    ]
  }
});
</script>

<template>
  <ReadingProgress/>
  <div class="px-4 sm:px-6 lg:px-8 max-w-4xl mx-auto pt-24 pb-12 lg:pb-24">
    <img v-reveal:wipe="{ duration: 1.1 }" alt="meeting-room" class="on-paper w-full mb-10 rounded-lg" src="/my-project/meeting-room.png">

    <div class="pb-12">
      <h1 v-reveal="{ y: 26 }" class="text-3xl font-bold text-accent mb-4">
        <span aria-hidden="true" class="heading-emoji">🏢</span> {{ copy.title }}
      </h1>
      <p v-reveal="{ y: 22 }" class="text-lg text-ink-2 leading-relaxed">{{ copy.lead }}</p>

      <ProjectStory :story="story">
        <MeetingRoomScene/>
      </ProjectStory>
    </div>

    <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg">
      <h2 class="text-2xl font-semibold mb-6">
        <span aria-hidden="true" class="heading-emoji">👤</span> {{ copy.user }}
      </h2>
      <div class="space-y-6 py-6">
        <Swiper
            :autoplay="{
          delay: 1000,
          disableOnInteraction: false,
          pauseOnMouseEnter: true
        }"
            :effect="'cards'"
            :grab-cursor="true"
            :modules="swiperModules"
            class="w-full max-w-2xl mx-auto mySwiper"
        >
          <SwiperSlide v-for="(image, index) in userDashboardImages" :key="index" class="swiper-slide">
            <img
                :alt="image.alt"
                :src="image.src"
                class="w-full h-full object-cover rounded-lg shadow-md"
            >
          </SwiperSlide>
        </Swiper>
      </div>
      <h3 class="text-xl font-semibold mb-4">{{ copy.can }}</h3>
      <ul class="space-y-3">
        <li v-for="(job, i) in copy.userJobs" :key="job" class="flex items-center">
          <span aria-hidden="true" class="emoji-wrapper">{{ USER_ICONS[i] }}</span>
          <span>{{ job }}</span>
        </li>
      </ul>
    </section>

    <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8">
      <h2 class="text-2xl font-semibold mb-6">
        <span aria-hidden="true" class="heading-emoji">👨‍💼</span> {{ copy.admin }}
      </h2>
      <img v-reveal:wipe="{ duration: 1.1 }" alt="admin-dashboard" class="on-paper w-full rounded-lg shadow-md mb-6" src="/my-project/admin-dashbord.png">
      <h3 class="text-xl font-semibold mb-4">{{ copy.can }}</h3>
      <ul class="space-y-3">
        <li v-for="(job, i) in copy.adminJobs" :key="job" class="flex items-center">
          <span aria-hidden="true" class="emoji-wrapper">{{ ADMIN_ICONS[i] }}</span>
          <span>{{ job }}</span>
        </li>
      </ul>
    </section>

    <section v-reveal="{ y: 44 }" class="bg-surface p-6 rounded-lg mt-8">
      <h2 class="text-2xl font-semibold mb-6">
        <span aria-hidden="true" class="heading-emoji">⚙️</span> {{ copy.stack }}
      </h2>
      <ul class="space-y-3">
        <li v-for="(layer, i) in copy.layers" :key="layer" class="flex items-center">
          <span aria-hidden="true" class="emoji-wrapper">{{ LAYER_ICONS[i] }}</span>
          <span>{{ layer }}</span>
        </li>
      </ul>
    </section>

    <NextSteps :lead="story.nextLead" :steps="story.next"/>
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

.flex {
  transition: transform 0.3s ease;
}

.flex:hover {
  transform: translateX(5px);
}

h1, h2, h3 {
  letter-spacing: 0.05em;
}
</style>
