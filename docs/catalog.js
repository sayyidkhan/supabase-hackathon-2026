const grid = document.querySelector('#projects');
const search = document.querySelector('#search');
const sort = document.querySelector('#sort');
const count = document.querySelector('#project-count');
const empty = document.querySelector('#empty');
const ranked = Array.from(grid.children);
const collator = new Intl.Collator('en-SG', { sensitivity: 'base', numeric: true });
const alphabetical = [...ranked].sort((first, second) =>
  collator.compare(first.querySelector('h2').textContent, second.querySelector('h2').textContent),
);

function normalize(value) {
  return value.normalize('NFKD').replace(/\p{M}/gu, '').toLocaleLowerCase('en-SG');
}

const keywords = new Map(ranked.map((card) => [
  card,
  normalize([...card.querySelectorAll('h2, .byline, .description')].map((item) => item.textContent).join(' ')),
]));

function filterProjects() {
  const terms = normalize(search.value).trim().split(/\s+/).filter(Boolean);
  let visible = 0;

  for (const card of ranked) {
    card.hidden = !terms.every((term) => keywords.get(card).includes(term));
    visible += Number(!card.hidden);
  }

  count.textContent = visible === ranked.length
    ? `${ranked.length} projects`
    : `${visible} of ${ranked.length} projects`;
  empty.hidden = visible > 0;
}

search.addEventListener('input', filterProjects);
sort.addEventListener('change', () => {
  grid.append(...(sort.value === 'title' ? alphabetical : ranked));
});
document.querySelector('#controls').hidden = false;
filterProjects();
