// Blog comments, stored in GitHub Discussions and shown by giscus (https://giscus.app).
// They load once the reader gets near the end of the post. Before that, nothing is requested
// from giscus or GitHub. privacy.html describes this, so update it when this changes.

const GISCUS = {
    repo: 'jMampaey/portfolio_website',
    repoId: 'R_kgDORBdU-A',
    category: 'Announcements',
    // From https://giscus.app, after enabling Discussions and installing the giscus app.
    // The comment section stays hidden while this is empty.
    categoryId: 'DIC_kwDORBdU-M4DO8rO',
};

const giscusThemeUrl = new URL('../css/giscus-theme.css', document.currentScript.src);

// giscus can't read files from the local dev server, so there the theme is sent to it instead
const isLocalPreview = giscusThemeUrl.protocol !== 'https:';

async function toDataUrl(url) {
    const blob = await (await fetch(url, { cache: 'no-store' })).blob();
    return new Promise((resolve) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result);
        reader.readAsDataURL(blob);
    });
}

async function sendThemeToGiscus(iframe) {
    let css = await (await fetch(giscusThemeUrl, { cache: 'no-store' })).text();
    for (const [, font] of css.matchAll(/url\('([^']+)'\)/g)) {
        css = css.replace(font, await toDataUrl(new URL(font, giscusThemeUrl)));
    }
    const theme = `data:text/css,${encodeURIComponent(css)}`;
    iframe.contentWindow.postMessage({ giscus: { setConfig: { theme } } }, 'https://giscus.app');
}

function loadComments(section) {
    const container = section.querySelector('.giscus');

    const script = document.createElement('script');
    script.src = 'https://giscus.app/client.js';
    script.crossOrigin = 'anonymous';
    Object.assign(script.dataset, {
        ...GISCUS,
        mapping: 'specific',
        term: container.dataset.term,
        strict: '1',
        reactionsEnabled: '1',
        inputPosition: 'top',
        lang: 'en',
        // Locally this starts with an empty theme: a built-in one could finish loading after
        // ours, and giscus would then replace ours with it.
        theme: isLocalPreview ? 'data:text/css,' : giscusThemeUrl.href,
    });
    script.addEventListener('error', () => {
        container.textContent = 'The comments could not be loaded. An ad or script blocker may be stopping giscus.app.';
    });
    if (isLocalPreview) {
        // The first message from giscus means it is ready to receive the theme
        window.addEventListener('message', (event) => {
            if (event.origin === 'https://giscus.app') {
                sendThemeToGiscus(container.querySelector('iframe'));
            }
        }, { once: true });
    }
    section.append(script);
}

const commentSection = document.querySelector('[data-comments]');

if (commentSection && GISCUS.categoryId) {
    commentSection.hidden = false;

    const commentsObserver = new IntersectionObserver((entries) => {
        if (entries.some((entry) => entry.isIntersecting)) {
            commentsObserver.disconnect();
            loadComments(commentSection);
        }
    }, { rootMargin: '400px 0px' });

    // Coming back from signing in with GitHub: load right away, giscus reads the sign-in from the URL
    if (new URLSearchParams(location.search).has('giscus')) {
        loadComments(commentSection);
    } else {
        commentsObserver.observe(commentSection);
    }
}
