const projectSearch = document.querySelector("#project-search");
const aiFilter = document.querySelector("#ai-filter");
const searchStatus = document.querySelector(".search-status");
const projectSections = Array.from(document.querySelectorAll(".project-section"), (section) => ({
	section,
	link: document.querySelector(`.category-nav a[href="#${section.id}"]`),
	cards: Array.from(section.querySelectorAll(".project-card"), (card) => ({
		card,
		ai: card.dataset.ai ?? "",
		text: [card.querySelector("h4").textContent, card.querySelector("p")?.textContent,
			card.querySelector("[data-developer]")?.textContent, card.href].filter(Boolean).join(" ").toLowerCase(),
	})),
}));

function filterProjects() {
	const terms = projectSearch.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
	const ai = aiFilter.value;
	const filtering = terms.length > 0 || ai !== "all";
	let matches = 0;

	for (const { section, link, cards } of projectSections) {
		let sectionMatches = 0;
		for (const { card, text, ai: cardAi } of cards) {
			card.hidden = !terms.every((term) => text.includes(term)) || (ai !== "all" && cardAi !== ai);
			if (!card.hidden) sectionMatches++;
		}
		section.hidden = filtering && sectionMatches === 0;
		link.hidden = section.hidden;
		matches += sectionMatches;
	}

	searchStatus.textContent = filtering && matches === 0 ? "No projects found." : "";
}

projectSearch.addEventListener("input", filterProjects);
aiFilter.addEventListener("change", filterProjects);
projectSearch.hidden = false;
aiFilter.closest("label").hidden = false;
filterProjects();
