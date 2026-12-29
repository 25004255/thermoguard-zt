export let lang = localStorage.getItem('tg-lang') === 'vi' ? 'vi' : 'en';
const copy = {};
await Promise.all(['en','vi'].map(async id => {
    copy[id] = await (await fetch('/i18n/' + id + '.json')).json();
}));
export function language(id) {
    lang = id;
    localStorage.setItem('tg-lang', id);
    document.documentElement.lang = id;
}
export function t(key, values={}) {
    return String(copy[lang][key] ?? copy.en[key] ?? key ?? '—')
        .replace(/\{(\w+)\}/g, (_, id) => values[id] ?? '—');
}
export function num(x,d=1) {
    return Number.isFinite(x) ? x.toLocaleString(lang === 'vi' ? 'vi-VN' : 'en-US',
        {maximumFractionDigits:d,minimumFractionDigits:d}) : '—';
}
