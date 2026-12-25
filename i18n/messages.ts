/**
 * Translations, as plain nested objects.
 *
 * Not `@nuxtjs/i18n`: it installs cleanly now, but pulls in ~330 packages and
 * moves Vue, Babel and esbuild underneath a working site. This needs message
 * lookup and a remembered choice, not route prefixes, pluralisation rules or
 * locale-aware date formatting — so it is a composable over two objects.
 *
 * English is the source of truth. A key missing from `th` falls back to the
 * English string rather than rendering the key, so a half-finished translation
 * degrades into a readable page instead of a broken one.
 *
 * Keys are namespaced by where they appear. Page prose lives under `pages.*` and
 * is added a page at a time; the shell below is complete.
 */

export const LOCALES = ['en', 'th'] as const
export type Locale = typeof LOCALES[number]

export const LOCALE_LABEL: Record<Locale, string> = {
    en: 'EN',
    th: 'ไทย'
}

export const messages = {
    en: {
        nav: {
            home: 'Home',
            about: 'About My Self',
            projects: 'Projects',
            brand: 'Sivakorn Suttisom',
            menu: 'Menu'
        },
        theme: {
            system: 'Theme: follows your system',
            light: 'Theme: light',
            dark: 'Theme: dark'
        },
        locale: {
            switch: 'Change language',
            current: 'Language'
        },
        footer: {
            name: 'Sivakorn Suttisom',
            role: 'Full-stack developer, Thailand',
            email: 'Email',
            builtWith: 'Built with Nuxt and GSAP',
            backToTop: 'Back to top'
        },
        home: {
            whoIAm: 'Who I am',
            whereWorked: 'Where I have worked',
            buildWith: 'What I build with',
            certificates: 'Certificates',
            projects: 'Projects'
        },
        about: {
            name: 'Who I am',
            statement: 'What I do',
            experience: 'Where I have worked',
            certificates: 'Certificates',
            hobbies: 'Away from the keyboard'
        },
        common: {
            replay: 'Replay',
            scrollHint: 'Scroll to follow',
            liveOn: 'Live on',
            sourceOn: 'Published on',
            viewProject: 'View Project',
            hobbies: '🎨 My Creative Hobbies 🎯',
            myProjects: 'My Projects',
            moreProjects: '+ MORE PROJECTS',
            scrollHintShort: 'scroll →'
        }
    },

    th: {
        nav: {
            home: 'หน้าแรก',
            about: 'เกี่ยวกับผม',
            projects: 'ผลงาน',
            brand: 'ศิวกร สุทธิสม',
            menu: 'เมนู'
        },
        theme: {
            system: 'ธีม: ตามระบบ',
            light: 'ธีม: สว่าง',
            dark: 'ธีม: มืด'
        },
        locale: {
            switch: 'เปลี่ยนภาษา',
            current: 'ภาษา'
        },
        footer: {
            name: 'ศิวกร สุทธิสม',
            role: 'Full-stack Developer, ประเทศไทย',
            email: 'อีเมล',
            builtWith: 'สร้างด้วย Nuxt และ GSAP',
            backToTop: 'กลับขึ้นบน'
        },
        home: {
            whoIAm: 'ผมคือใคร',
            whereWorked: 'เคยทำงานที่ไหนมาบ้าง',
            buildWith: 'ใช้อะไรทำงาน',
            certificates: 'ใบรับรอง',
            projects: 'ผลงาน'
        },
        about: {
            name: 'ผมคือใคร',
            statement: 'ผมทำอะไร',
            experience: 'เคยทำงานที่ไหนมาบ้าง',
            certificates: 'ใบรับรอง',
            hobbies: 'เวลาที่ไม่ได้อยู่หน้าคีย์บอร์ด'
        },
        common: {
            replay: 'เล่นอีกครั้ง',
            scrollHint: 'เลื่อนเพื่อดูต่อ',
            liveOn: 'ใช้งานจริงที่',
            sourceOn: 'เผยแพร่ที่',
            viewProject: 'ดูโปรเจกต์',
            hobbies: '🎨 งานอดิเรกสายสร้างสรรค์ 🎯',
            myProjects: 'ผลงานของผม',
            moreProjects: '+ ดูผลงานทั้งหมด',
            scrollHintShort: 'เลื่อน →'
        }
    }
} as const
