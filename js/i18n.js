const DECK_CATEGORY_MAP = {
	investigator: "investigator",
	Investigator: "investigator",
	monster: "monster",
	Monster: "monster",
	artifact: "artifact",
	Artifact: "artifact",
	condition: "condition",
	Condition: "condition",
	spell: "spell",
	Spell: "spell",
	uniqueAsset: "uniqueAsset",
	"Unique Asset": "uniqueAsset",
	asset: "asset",
	Asset: "asset",
	mythos: "mythos",
	Mythos: "mythos",
	Box: "mythos",
	"": "mythos",
};

function getI18nData() {
	return typeof I18N_KR !== "undefined" ? I18N_KR : null;
}

function resolveDeckCategory(deckKey) {
	if (!deckKey) return "mythos";
	return DECK_CATEGORY_MAP[deckKey] || deckKey;
}

function tUI(key, vars) {
	const data = getI18nData();
	let text = (data && data.ui && data.ui[key]) || key;
	if (vars) {
		Object.keys(vars).forEach((varKey) => {
			text = text.replaceAll(`{${varKey}}`, vars[varKey]);
		});
	}
	return text;
}

function tDeckName(name) {
	const data = getI18nData();
	return (data && data.decks && data.decks[name]) || name;
}

function tDeckSubtitle(subtitle) {
	if (!subtitle) return "";
	const trimmed = subtitle.trim();
	const data = getI18nData();
	const translated = (data && data.decks && data.decks[trimmed]) || trimmed;
	return (subtitle.startsWith(" ") ? " " : "") + translated;
}

function tExpansion(name) {
	const data = getI18nData();
	return (data && data.expansions && data.expansions[name]) || name;
}

function tAncientOne(name) {
	const data = getI18nData();
	return (data && data.ancientOnes && data.ancientOnes[name]) || name;
}

function tTrait(trait) {
	const data = getI18nData();
	return (data && data.traits && data.traits[trait]) || trait;
}

function tCard(deckKey, cardName) {
	const data = getI18nData();
	if (!data || !data.cards) return cardName;
	const category = resolveDeckCategory(deckKey);
	const map = data.cards[category];
	return (map && map[cardName]) || cardName;
}

function applyStaticI18n(root = document) {
	if (root === document) {
		document.title = tUI("Eldritch Horror Card Clerk+");
	}

	root.querySelectorAll("[data-i18n]").forEach((el) => {
		el.textContent = tUI(el.getAttribute("data-i18n"));
	});

	root.querySelectorAll("[data-i18n-trait]").forEach((el) => {
		el.textContent = tTrait(el.getAttribute("data-i18n-trait"));
	});

	root.querySelectorAll("[data-i18n-deck]").forEach((el) => {
		el.textContent = tDeckName(el.getAttribute("data-i18n-deck"));
	});

	root.querySelectorAll("[data-i18n-unchecked]").forEach((el) => {
		el.setAttribute("data-unchecked", tUI(el.getAttribute("data-i18n-unchecked")));
	});

	root.querySelectorAll("[data-i18n-checked]").forEach((el) => {
		el.setAttribute("data-checked", tUI(el.getAttribute("data-i18n-checked")));
	});
}
