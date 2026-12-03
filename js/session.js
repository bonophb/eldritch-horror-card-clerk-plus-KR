function saveGame() {
	try {
		const saveItem = {
			expansions,
			decks,
			deckVisibility,
			mythosDeck,
			boxMythosDeck,
		};
		localStorage.setItem("Eldritch Horror Session", JSON.stringify(saveItem));
	} catch (e) {
		console.log(e);
	}
}

function loadGame() {
	try {
		const savedItem = JSON.parse(localStorage.getItem("Eldritch Horror Session"));
		if (!savedItem) {
			return;
		}

		deckVisibility = savedItem.deckVisibility || {};
		resetGlobalVariables();
		loadExpansions(savedItem);
		loadDecks(savedItem);
		renderDeckPanels();
		renderMythosDeckPanel();
		if (mythosDeck) {
			renderInitMythosDeck();
		}
		renderDeckVisibilityPanel();
		switchToView("mainView");
	} catch (e) {
		console.log(e);
	}
}

function loadDecks(savedItem) {
	savedItem.decks.forEach((item) => {
		const meta = deckData.find((d) => d.name === item.name);
		const canRearrangeTop = item.canRearrangeTop !== undefined ? item.canRearrangeTop : !!(meta && meta.canRearrangeTop);
		decks.push(new deck(item.name, item.subtitle, item.cssClass, item.availableCards, item.playedCards, canRearrangeTop));
	});

	const savedMythos = savedItem.mythosDeck;
	if (savedMythos) {
		mythosDeck = new deck(
			savedMythos.name,
			savedMythos.subtitle,
			savedMythos.cssClass || "mythos",
			savedMythos.availableCards,
			savedMythos.playedCards
		);
	}

	const savedBoxMythos = savedItem.boxMythosDeck;
	if (savedBoxMythos) {
		boxMythosDeck = new deck(
			savedBoxMythos.name,
			savedBoxMythos.subtitle,
			savedBoxMythos.cssClass || "mythos",
			savedBoxMythos.availableCards,
			savedBoxMythos.playedCards
		);
	}
}

function loadExpansions(savedItem) {
	expansions.push(...savedItem.expansions);

	const expansionsSelected = document.getElementsByName("expansions");
	for (let i = 0; i < expansionsSelected.length; i++) {
		expansionsSelected[i].checked = expansions.includes(Number(expansionsSelected[i].value));
	}
}
