function renderRearrageTopCards(deckIndex) {
	const fieldSet = document.querySelector(`form[deckIndex='${deckIndex}'] .rearrange-top`);
	if (fieldSet.style.display === "none") {
		removeDrake(deckIndex);
		renderTopCards(deckIndex);
		makeTopCardsDraggable(deckIndex);
	}

	toggleSectionByClassName.call(fieldSet);
}

function removeDrake(deckIndex) {
	// If drakes aren't removed when a tag content changes, dragging won't work
	if (drakes.hasOwnProperty(deckIndex) && drakes[deckIndex]) {
		drakes[deckIndex].destroy();
	}
}

function renderTopCards(deckIndex) {
	const cardTemplate = document.getElementById("lastDrawnCardItemTemplate");
	const topCardNode = document.createDocumentFragment();
	const drawnCardPlaceholder = document.querySelector(`form[deckIndex='${deckIndex}'] .top-cards`);
	const badgeNode = document.createElement("span");
	const currentDeck = decks[deckIndex];
	const deckKey = currentDeck.cssClass || currentDeck.name;

	badgeNode.classList.add("badge");

	for (let i = 0; i < 5 && i < currentDeck.availableCards.length; i++) {
		const card = currentDeck.availableCards[i];
		const itemNode = cardTemplate.content.cloneNode(true);
		const itemTraitsNode = itemNode.querySelector(".last-drawn__traits");
		const traitList = Array.from(card.traits).sort((a, b) => tTrait(a).localeCompare(tTrait(b), "ko"));
		const nameNode = itemNode.querySelector(".last-drawn__name");

		nameNode.textContent = tCard(deckKey, card.name);
		nameNode.setAttribute("data-card-id", String(card.id));

		traitList.forEach((trait) => {
			const traitNode = badgeNode.cloneNode();
			traitNode.textContent = tTrait(trait);
			itemTraitsNode.appendChild(traitNode);
		});

		topCardNode.appendChild(itemNode);
	}

	drawnCardPlaceholder.replaceChildren(topCardNode);

	// Overflow style is set to prevent mobile's screen scrolling while dragging on Blink
	// See https://chromestatus.com/feature/5093566007214080
	// touch-action: none doesn't work for some reason
	for (let ele of document.getElementsByClassName("last-drawn")) {
		ele.addEventListener("touchstart", () => {
			document.body.setAttribute("style", "height: 100vh; overflow: hidden;");
		});
		ele.addEventListener("touchend", () => {
			document.body.setAttribute("style", "");
		});
	}
}

function makeTopCardsDraggable(deckIndex) {
	drakes[deckIndex] = dragula([...document.querySelectorAll(".top-cards")], {
		accepts: function (_, target, source, _) {
			return source === target;
		},
		revertOnSpill: true,
	});
}

function rearrangeTopCards(deckIndex) {
	toggleSectionByClassName.call(document.querySelector(`form[deckIndex='${deckIndex}'] .rearrange-top`));

	const currentDeck = decks[deckIndex];
	const deckKey = currentDeck.cssClass || currentDeck.name;
	const drawnCards = document.querySelectorAll(`form[deckIndex='${deckIndex}'] .top-cards .last-drawn__name`);
	const topCards = currentDeck.availableCards.splice(0, drawnCards.length);
	const reorderedTopCards = [];

	for (let i = 0; i < drawnCards.length; i++) {
		const cardId = drawnCards[i].getAttribute("data-card-id");
		let idx = topCards.findIndex((x) => String(x.id) === cardId);
		if (idx === -1) {
			idx = topCards.findIndex((x) => tCard(deckKey, x.name) === drawnCards[i].textContent || x.name === drawnCards[i].textContent);
		}
		if (idx !== -1) {
			reorderedTopCards.push(topCards.splice(idx, 1)[0]);
		}
	}

	if (topCards.length > 0) {
		reorderedTopCards.push(...topCards);
	}
	currentDeck.availableCards.unshift(...reorderedTopCards);
	saveGame();
}
