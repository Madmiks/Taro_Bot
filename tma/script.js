// Initialize Telegram WebApp
const tg = window.Telegram.WebApp;
tg.expand();

// Determine User Info
let userId = 792876040; // Default for testing in browser
let username = "Guest";

if (tg.initDataUnsafe && tg.initDataUnsafe.user) {
    userId = tg.initDataUnsafe.user.id;
    username = tg.initDataUnsafe.user.username || tg.initDataUnsafe.user.first_name || "User";
}

// Major Arcana & Minor Arcana list
const majorArcana = [
    { id: 0, name_ru: "Шут", name_en: "The Fool", symbol: "🃏" },
    { id: 1, name_ru: "Маг", name_en: "The Magician", symbol: "🧙‍♂️" },
    { id: 2, name_ru: "Верховная Жрица", name_en: "The High Priestess", symbol: "📖" },
    { id: 3, name_ru: "Императрица", name_en: "The Empress", symbol: "👑" },
    { id: 4, name_ru: "Император", name_en: "The Emperor", symbol: "🛡️" },
    { id: 5, name_ru: "Иерофант", name_en: "The Hierophant", symbol: "⛪" },
    { id: 6, name_ru: "Влюбленные", name_en: "The Lovers", symbol: "❤️" },
    { id: 7, name_ru: "Колесница", name_en: "The Chariot", symbol: "⚔️" },
    { id: 8, name_ru: "Сила", name_en: "Strength", symbol: "🦁" },
    { id: 9, name_ru: "Отшельник", name_en: "The Hermit", symbol: "🏮" },
    { id: 10, name_ru: "Колесо Фортуны", name_en: "Wheel of Fortune", symbol: "🎡" },
    { id: 11, name_ru: "Справедливость", name_en: "Justice", symbol: "⚖️" },
    { id: 12, name_ru: "Повешенный", name_en: "The Hanged Man", symbol: "🌳" },
    { id: 13, name_ru: "Смерть", name_en: "Death", symbol: "💀" },
    { id: 14, name_ru: "Умеренность", name_en: "Temperance", symbol: "🏺" },
    { id: 15, name_ru: "Дьявол", name_en: "The Devil", symbol: "🔥" },
    { id: 16, name_ru: "Башня", name_en: "The Tower", symbol: "⚡" },
    { id: 17, name_ru: "Звезда", name_en: "The Star", symbol: "✨" },
    { id: 18, name_ru: "Луна", name_en: "The Moon", symbol: "🌙" },
    { id: 19, name_ru: "Солнце", name_en: "The Sun", symbol: "☀️" },
    { id: 20, name_ru: "Суд", name_en: "Judgement", symbol: "🔔" },
    { id: 21, name_ru: "Мир", name_en: "The World", symbol: "🌍" },

    // Wands
    { id: 22, name_ru: "Туз Жезлов", name_en: "Ace of Wands", symbol: "🪄" },
    { id: 23, name_ru: "Двойка Жезлов", name_en: "Two of Wands", symbol: "🪄" },
    { id: 24, name_ru: "Тройка Жезлов", name_en: "Three of Wands", symbol: "🪄" },
    { id: 25, name_ru: "Четверка Жезлов", name_en: "Four of Wands", symbol: "🪄" },
    { id: 26, name_ru: "Пятерка Жезлов", name_en: "Five of Wands", symbol: "🪄" },
    { id: 27, name_ru: "Шестерка Жезлов", name_en: "Six of Wands", symbol: "🪄" },
    { id: 28, name_ru: "Семерка Жезлов", name_en: "Seven of Wands", symbol: "🪄" },
    { id: 29, name_ru: "Восьмерка Жезлов", name_en: "Eight of Wands", symbol: "🪄" },
    { id: 30, name_ru: "Девятка Жезлов", name_en: "Nine of Wands", symbol: "🪄" },
    { id: 31, name_ru: "Десятка Жезлов", name_en: "Ten of Wands", symbol: "🪄" },
    { id: 32, name_ru: "Паж Жезлов", name_en: "Page of Wands", symbol: "🪄" },
    { id: 33, name_ru: "Рыцарь Жезлов", name_en: "Knight of Wands", symbol: "🪄" },
    { id: 34, name_ru: "Королева Жезлов", name_en: "Queen of Wands", symbol: "🪄" },
    { id: 35, name_ru: "Король Жезлов", name_en: "King of Wands", symbol: "🪄" },

    // Cups
    { id: 36, name_ru: "Туз Кубков", name_en: "Ace of Cups", symbol: "🍷" },
    { id: 37, name_ru: "Двойка Кубков", name_en: "Two of Cups", symbol: "🍷" },
    { id: 38, name_ru: "Тройка Кубков", name_en: "Three of Cups", symbol: "🍷" },
    { id: 39, name_ru: "Четверка Кубков", name_en: "Four of Cups", symbol: "🍷" },
    { id: 40, name_ru: "Пятерка Кубков", name_en: "Five of Cups", symbol: "🍷" },
    { id: 41, name_ru: "Шестерка Кубков", name_en: "Six of Cups", symbol: "🍷" },
    { id: 42, name_ru: "Семерка Кубков", name_en: "Seven of Cups", symbol: "🍷" },
    { id: 43, name_ru: "Восьмерка Кубков", name_en: "Eight of Cups", symbol: "🍷" },
    { id: 44, name_ru: "Девятка Кубков", name_en: "Nine of Cups", symbol: "🍷" },
    { id: 45, name_ru: "Десятка Кубков", name_en: "Ten of Cups", symbol: "🍷" },
    { id: 46, name_ru: "Паж Кубков", name_en: "Page of Cups", symbol: "🍷" },
    { id: 47, name_ru: "Рыцарь Кубков", name_en: "Knight of Cups", symbol: "🍷" },
    { id: 48, name_ru: "Королева Кубков", name_en: "Queen of Cups", symbol: "🍷" },
    { id: 49, name_ru: "Король Кубков", name_en: "King of Cups", symbol: "🍷" },

    // Swords
    { id: 50, name_ru: "Туз Мечей", name_en: "Ace of Swords", symbol: "⚔️" },
    { id: 51, name_ru: "Двойка Мечей", name_en: "Two of Swords", symbol: "⚔️" },
    { id: 52, name_ru: "Тройка Мечей", name_en: "Three of Swords", symbol: "⚔️" },
    { id: 53, name_ru: "Четверка Мечей", name_en: "Four of Swords", symbol: "⚔️" },
    { id: 54, name_ru: "Пятерка Мечей", name_en: "Five of Swords", symbol: "⚔️" },
    { id: 55, name_ru: "Шестерка Мечей", name_en: "Six of Swords", symbol: "⚔️" },
    { id: 56, name_ru: "Семерка Мечей", name_en: "Seven of Swords", symbol: "⚔️" },
    { id: 57, name_ru: "Восьмерка Мечей", name_en: "Eight of Swords", symbol: "⚔️" },
    { id: 58, name_ru: "Девятка Мечей", name_en: "Nine of Swords", symbol: "⚔️" },
    { id: 59, name_ru: "Десятка Мечей", name_en: "Ten of Swords", symbol: "⚔️" },
    { id: 60, name_ru: "Паж Мечей", name_en: "Page of Swords", symbol: "⚔️" },
    { id: 61, name_ru: "Рыцарь Мечей", name_en: "Knight of Swords", symbol: "⚔️" },
    { id: 62, name_ru: "Королева Мечей", name_en: "Queen of Swords", symbol: "⚔️" },
    { id: 63, name_ru: "Король Мечей", name_en: "King of Swords", symbol: "⚔️" },

    // Pentacles
    { id: 64, name_ru: "Туз Пентаклей", name_en: "Ace of Pentacles", symbol: "🪙" },
    { id: 65, name_ru: "Двойка Пентаклей", name_en: "Two of Pentacles", symbol: "🪙" },
    { id: 66, name_ru: "Тройка Пентаклей", name_en: "Three of Pentacles", symbol: "🪙" },
    { id: 67, name_ru: "Четверка Пентаклей", name_en: "Four of Pentacles", symbol: "🪙" },
    { id: 68, name_ru: "Пятерка Пентаклей", name_en: "Five of Pentacles", symbol: "🪙" },
    { id: 69, name_ru: "Шестерка Пентаклей", name_en: "Six of Pentacles", symbol: "🪙" },
    { id: 70, name_ru: "Семерка Пентаклей", name_en: "Seven of Pentacles", symbol: "🪙" },
    { id: 71, name_ru: "Восьмерка Пентаклей", name_en: "Eight of Pentacles", symbol: "🪙" },
    { id: 72, name_ru: "Девятка Пентаклей", name_en: "Nine of Pentacles", symbol: "🪙" },
    { id: 73, name_ru: "Десятка Пентаклей", name_en: "Ten of Pentacles", symbol: "🪙" },
    { id: 74, name_ru: "Паж Пентаклей", name_en: "Page of Pentacles", symbol: "🪙" },
    { id: 75, name_ru: "Рыцарь Пентаклей", name_en: "Knight of Pentacles", symbol: "🪙" },
    { id: 76, name_ru: "Королева Пентаклей", name_en: "Queen of Pentacles", symbol: "🪙" },
    { id: 77, name_ru: "Король Пентаклей", name_en: "King of Pentacles", symbol: "🪙" }
];

// App State
let currentLayout = "one_card";
let requiredCardsCount = 1;
let selectedCards = [];
let deckOrder = [...Array(78).keys()]; // array 0-77
let userCoins = 1;
let selectedDesign = localStorage.getItem("selected_design") || "gothic";

// Roman numerals mapping
const romanNumerals = ["0", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX", "XXI"];

// UI Elements
const balanceCountEl = document.getElementById("balance-count");
const cardsContainer = document.getElementById("cards-container");
const selectionSlotsEl = document.getElementById("selection-slots");
const btnInterpret = document.getElementById("btn-interpret");
const readingOutputEl = document.getElementById("reading-output");
const readingCardsResultsEl = document.getElementById("reading-cards-results");
const questionInput = document.getElementById("question-input");
const birthDateInput = document.getElementById("birthdate-input");
const destinySection = document.getElementById("destiny-card-section");
const refLinkInput = document.getElementById("ref-link-input");
const loadingOverlay = document.getElementById("loading-overlay");
const loadingText = document.getElementById("loading-text");

// Initialize TMA
document.addEventListener("DOMContentLoaded", () => {
    // Set referral link template
    const botUsername = "AI_Tarologist_bot"; // Change this if needed
    refLinkInput.value = `https://t.me/${botUsername}?start=ref_${userId}`;

    // Fetch user info from backend
    fetchUserInfo();
    fetchDesigns();

    // Render starting setup
    initLayoutSlots();
    renderDeck();
});

// Fetch User Info
async function fetchUserInfo() {
    try {
        const res = await fetch(`/taro/api/user_info?tg_id=${userId}&username=${encodeURIComponent(username)}`);
        const data = await res.json();
        if (res.ok) {
            userCoins = data.coins;
            balanceCountEl.innerText = userCoins;

            if (data.birth_date) {
                birthDateInput.value = data.birth_date;
                renderDestinyReading(data.birth_date, data.destiny_reading);
            }
        }
    } catch (e) {
        console.error("Error fetching user info:", e);
    }
}

// Select layout type
function selectLayout(type, cost) {
    if (selectedCards.length > 0) {
        if (!confirm("Смена расклада сбросит выбранные карты. Продолжить?")) {
            return;
        }
    }

    currentLayout = type;
    requiredCardsCount = (type === "one_card") ? 1 : 3;

    document.getElementById("opt-one").classList.toggle("active", type === "one_card");
    document.getElementById("opt-triplet").classList.toggle("active", type === "triplet");

    resetSelection();
}

// Initialize layout selection slots
function initLayoutSlots() {
    selectionSlotsEl.innerHTML = "";
    selectedCards = [];

    for (let i = 0; i < requiredCardsCount; i++) {
        const slot = document.createElement("div");
        slot.className = "slot";
        slot.id = `slot-${i}`;

        const label = document.createElement("span");
        label.className = "slot-label";
        if (requiredCardsCount === 1) {
            label.innerText = "Ваша карта";
        } else {
            const labels = ["Прошлое", "Настоящее", "Будущее"];
            label.innerText = labels[i];
        }

        slot.appendChild(label);
        selectionSlotsEl.appendChild(slot);
    }
    btnInterpret.style.display = "none";
}

// Reset selected cards and slots
function resetSelection() {
    selectedCards = [];
    initLayoutSlots();
    renderDeck();
}

// Render Deck
function renderDeck() {
    cardsContainer.innerHTML = "";

    deckOrder.forEach(cardIdx => {
        const cardData = majorArcana[cardIdx];

        const cardEl = document.createElement("div");
        cardEl.className = "tarot-card";
        cardEl.dataset.id = cardData.id;

        // Front and Back faces
        const backFace = document.createElement("div");
        backFace.className = "tarot-card-face tarot-card-back";

        cardEl.appendChild(backFace);

        // Handle selection click
        cardEl.addEventListener("click", () => handleCardClick(cardEl, cardData));

        // If already selected, style it
        const isSel = selectedCards.some(c => c.card.id === cardData.id);
        if (isSel) {
            cardEl.classList.add("selected");
        }

        // If selection limit reached and this is not selected, disable it
        if (selectedCards.length >= requiredCardsCount && !isSel) {
            cardEl.classList.add("disabled");
        }

        cardsContainer.appendChild(cardEl);
    });
}

// Handle card click
function handleCardClick(cardEl, cardData) {
    const existingIndex = selectedCards.findIndex(c => c.card.id === cardData.id);

    if (existingIndex > -1) {
        // Unselect card
        selectedCards.splice(existingIndex, 1);
        cardEl.classList.remove("selected");
    } else {
        // Select card if capacity allows
        if (selectedCards.length < requiredCardsCount) {
            // Assign 50% chance of upright vs reversed position
            const isUpright = Math.random() > 0.5;
            selectedCards.push({ card: cardData, isUpright: isUpright });
            cardEl.classList.add("selected");
        }
    }

    updateSlots();

    // Disable remaining cards if limit reached
    const allCardElements = cardsContainer.querySelectorAll(".tarot-card");
    allCardElements.forEach(el => {
        const cId = parseInt(el.dataset.id);
        const isSel = selectedCards.some(c => c.card.id === cId);

        if (selectedCards.length >= requiredCardsCount) {
            if (!isSel) el.classList.add("disabled");
        } else {
            el.classList.remove("disabled");
        }
    });

    // Toggle action button
    btnInterpret.style.display = (selectedCards.length === requiredCardsCount) ? "block" : "none";
}

// Update slots presentation
function updateSlots() {
    for (let i = 0; i < requiredCardsCount; i++) {
        const slot = document.getElementById(`slot-${i}`);
        // Clear any card element from slot, keeping only the label
        const existingCardDesign = slot.querySelector(".card-front-design");
        if (existingCardDesign) {
            slot.removeChild(existingCardDesign);
        }

        slot.classList.remove("active");

        if (selectedCards[i]) {
            slot.classList.add("active");

            const item = selectedCards[i];
            const design = document.createElement("div");
            design.className = "card-front-design";

            if (selectedDesign === "emoji") {
                const num = document.createElement("span");
                num.className = "card-num";
                num.innerText = romanNumerals[item.card.id];

                const sym = document.createElement("span");
                sym.className = "card-symbol";
                sym.innerText = item.card.symbol;

                const name = document.createElement("span");
                name.className = "card-title-name";
                name.innerText = item.card.name_ru;

                design.appendChild(num);
                design.appendChild(sym);
                design.appendChild(name);
            } else {
                design.style.padding = "0";
                design.style.background = "transparent";
                design.style.border = "none";
                design.style.boxShadow = "none";

                const img = document.createElement("img");
                img.src = `/taro/images/designs/${selectedDesign}/card_${item.card.id}.png`;
                img.style.width = "100%";
                img.style.height = "100%";
                img.style.objectFit = "cover";
                img.style.borderRadius = "8px";
                img.style.border = "1.5px solid var(--gold)";
                if (!item.isUpright) {
                    img.style.transform = "rotate(180deg)";
                }

                design.appendChild(img);
            }

            const pos = document.createElement("span");
            pos.className = `card-pos-label ${item.isUpright ? 'card-pos-upright' : 'card-pos-reversed'}`;
            pos.innerText = item.isUpright ? "Прямая" : "Перевёрн.";

            if (selectedDesign !== "emoji") {
                pos.style.position = "absolute";
                pos.style.bottom = "4px";
                pos.style.zIndex = "10";
            }

            design.appendChild(pos);
            slot.appendChild(design);
        }
    }
}

// Shuffle deck animation
function shuffleDeck() {
    resetSelection();

    const cards = cardsContainer.querySelectorAll(".tarot-card");
    cards.forEach(el => el.classList.add("shuffling"));

    // Randomize deck order
    setTimeout(() => {
        deckOrder.sort(() => Math.random() - 0.5);
        cards.forEach(el => el.classList.remove("shuffling"));
        renderDeck();
        tg.HapticFeedback.notificationOccurred("success");
    }, 800);
}

// Submit layout query
async function submitLayout() {
    if (selectedCards.length !== requiredCardsCount) return;

    // Check local balance
    if (userCoins < 1) {
        alert("Недостаточно монет для расклада. Пожалуйста, пополните баланс.");
        openPaymentModal();
        return;
    }

    showLoading(true, "Связываемся с ИИ-Тарологом...");

    const payload = {
        user_id: userId,
        layout_type: currentLayout,
        question: questionInput.value.trim(),
        cards: selectedCards.map(c => ({
            id: c.card.id,
            name: c.card.name_ru,
            is_upright: c.isUpright
        }))
    };

    try {
        const res = await fetch("/taro/api/layout", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        const data = await res.json();
        showLoading(false);

        if (res.ok) {
            userCoins = data.coins;
            balanceCountEl.innerText = userCoins;
            renderReadingResult(data);
        } else {
            alert(data.detail || "Произошла ошибка при получении толкования.");
        }
    } catch (e) {
        showLoading(false);
        console.error("Error submitting layout:", e);
        alert("Ошибка сети. Не удалось отправить расклад.");
    }
}

// Render the resulting reading
function renderReadingResult(data) {
    readingOutputEl.style.display = "block";
    readingCardsResultsEl.innerHTML = "";

    const cardsList = data.cards; // list of cards

    if (data.layout_type === "one_card") {
        const card = cardsList[0];
        const block = document.createElement("div");
        block.className = "reading-card-block";

        block.innerHTML = `
            <h4>
                ${romanNumerals[card.id]}. ${card.name} 
                <span class="card-pos-label ${card.is_upright ? 'card-pos-upright' : 'card-pos-reversed'}">
                    ${card.is_upright ? 'Прямое положение' : 'Перевернутое положение'}
                </span>
            </h4>
            ${getCardImageHtml(card)}
            <div class="reading-text">${formatMarkdownToHtml(data.interpretation)}</div>
        `;
        readingCardsResultsEl.appendChild(block);
    } else if (data.layout_type === "triplet") {
        // Render Card 1 (Past)
        const c1 = cardsList[0];
        const b1 = document.createElement("div");
        b1.className = "reading-card-block";
        b1.innerHTML = `
            <h4 style="color: #a582ff;">Прошлое: ${romanNumerals[c1.id]}. ${c1.name} <span>(${c1.is_upright ? 'Прямое' : 'Перевернутое'})</span></h4>
            ${getCardImageHtml(c1)}
            <div class="reading-text">${formatMarkdownToHtml(data.interpretation_past || "")}</div>
        `;
        readingCardsResultsEl.appendChild(b1);

        // Render Card 2 (Present)
        const c2 = cardsList[1];
        const b2 = document.createElement("div");
        b2.className = "reading-card-block";
        b2.innerHTML = `
            <h4 style="color: #a582ff;">Настоящее: ${romanNumerals[c2.id]}. ${c2.name} <span>(${c2.is_upright ? 'Прямое' : 'Перевернутое'})</span></h4>
            ${getCardImageHtml(c2)}
            <div class="reading-text">${formatMarkdownToHtml(data.interpretation_present || "")}</div>
        `;
        readingCardsResultsEl.appendChild(b2);

        // Render Card 3 (Future)
        const c3 = cardsList[2];
        const b3 = document.createElement("div");
        b3.className = "reading-card-block";
        b3.id = `future-block-${data.layout_id}`;

        if (data.is_unlocked) {
            b3.innerHTML = `
                <h4 style="color: var(--gold);">Будущее и Совет: ${romanNumerals[c3.id]}. ${c3.name} <span>(${c3.is_upright ? 'Прямое' : 'Перевернутое'})</span></h4>
                ${getCardImageHtml(c3)}
                <div class="reading-text">${formatMarkdownToHtml(data.interpretation_future || "")}</div>
            `;
        } else {
            b3.innerHTML = `
                <h4 style="color: var(--gold);">Будущее и Совет: [Скрыто]</h4>
                <div class="locked-block">
                    <div class="lock-overlay">
                        <i class="fa-solid fa-lock lock-icon"></i>
                        <p>Используйте монету, чтобы открыть будущее и получить главный совет карт</p>
                        <button class="btn btn-gold" onclick="unlockFuture(${data.layout_id})" style="width: auto;">
                            Разблокировать будущее (1 <i class="fa-solid fa-coins" style="color: var(--gold); font-size: 11px;"></i>)
                        </button>
                    </div>
                    <div class="blur-content">
                        Скрытое будущее. Карты советуют вам обратить пристальное внимание на окружающих людей. Ближайшие события принесут вам долгожданные ответы.
                        Не бойтесь рисковать и доверять своей интуиции. Внутренний голос подскажет правильный путь.
                    </div>
                </div>
            `;
        }
        readingCardsResultsEl.appendChild(b3);
    }

    // Scroll to results
    readingOutputEl.scrollIntoView({ behavior: "smooth" });
}

// Unlock future card in Triplet layout
async function unlockFuture(layoutId) {
    if (userCoins < 1) {
        alert("Недостаточно монет для разблокировки будущего. Пожалуйста, пополните баланс.");
        openPaymentModal();
        return;
    }

    showLoading(true, "Открываем будущее...");

    try {
        const res = await fetch("/taro/api/unlock_layout", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ layout_id: layoutId })
        });

        const data = await res.json();
        showLoading(false);

        if (res.ok) {
            userCoins = data.coins;
            balanceCountEl.innerText = userCoins;

            // Re-render only the future card block
            const b3 = document.getElementById(`future-block-${layoutId}`);
            if (b3 && data.cards) {
                const c3 = data.cards[2];
                b3.innerHTML = `
                    <h4 style="color: var(--gold);">Будущее и Совет: ${romanNumerals[c3.id]}. ${c3.name} <span>(${c3.is_upright ? 'Прямое' : 'Перевернутое'})</span></h4>
                    ${getCardImageHtml(c3)}
                    <div class="reading-text">${formatMarkdownToHtml(data.interpretation_future)}</div>
                `;
                tg.HapticFeedback.notificationOccurred("success");
            }
        } else {
            alert(data.detail || "Не удалось разблокировать.");
        }
    } catch (e) {
        showLoading(false);
        console.error("Error unlocking layout:", e);
        alert("Ошибка сети при разблокировке.");
    }
}

// Save User Birth Date
async function saveBirthDate() {
    const dob = birthDateInput.value.trim();

    // Validate format DD.MM.YYYY
    const dobRegex = /^(0[1-9]|[12][0-9]|3[01])\.(0[1-9]|1[0-2])\.\d{4}$/;
    if (!dobRegex.test(dob)) {
        alert("Пожалуйста, введите дату рождения в формате ДД.ММ.ГГГГ");
        return;
    }

    showLoading(true, "Рассчитываем карту Судьбы...");

    try {
        const res = await fetch("/taro/api/save_birth_date", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ tg_id: userId, birth_date: dob })
        });

        const data = await res.json();
        showLoading(false);

        if (res.ok) {
            renderDestinyReading(dob, data.destiny_reading);
            tg.HapticFeedback.notificationOccurred("success");
        } else {
            alert(data.detail || "Не удалось сохранить дату.");
        }
    } catch (e) {
        showLoading(false);
        console.error("Error saving birth date:", e);
        alert("Ошибка сети при сохранении даты.");
    }
}

// Render Destiny reading based on numerology
function renderDestinyReading(dob, text) {
    destinySection.style.display = "block";
    destinySection.innerHTML = `
        <div class="glass-panel" style="margin-top: 16px;">
            <h3 class="serif-text" style="font-size: 18px; margin-bottom: 12px; color: var(--gold);">
                <i class="fa-solid fa-sparkles"></i> Ваша Карта Судьбы
            </h3>
            <div class="reading-text">${formatMarkdownToHtml(text)}</div>
        </div>
    `;
}

// Fetch and render layout history
async function fetchHistory() {
    const listEl = document.getElementById("history-list");
    listEl.innerHTML = "<p style='text-align: center; color: var(--text-muted);'>Загрузка истории...</p>";

    try {
        const res = await fetch(`/taro/api/history?tg_id=${userId}`);
        const data = await res.json();

        if (res.ok) {
            listEl.innerHTML = "";
            if (data.length === 0) {
                listEl.innerHTML = "<p style='text-align: center; color: var(--text-muted);'>У вас пока нет сохраненных раскладов.</p>";
                return;
            }

            data.forEach(item => {
                const el = document.createElement("div");
                el.className = "history-item";

                const formattedDate = new Date(item.created_at).toLocaleDateString("ru-RU", {
                    day: "2-digit",
                    month: "2-digit",
                    year: "numeric",
                    hour: "2-digit",
                    minute: "2-digit"
                });

                const cardsStr = item.cards.map(c => `${c.name} (${c.is_upright ? 'Прямая' : 'Перевернутая'})`).join(", ");
                const typeName = item.layout_type === "one_card" ? "Карта дня" : "Триплет";

                el.innerHTML = `
                    <div class="history-header">
                        <span class="history-type">${typeName}</span>
                        <span class="history-date">${formattedDate}</span>
                    </div>
                    <div class="history-cards"><i class="fa-solid fa-layer-group" style="color: var(--gold); margin-right: 6px;"></i>${cardsStr}</div>
                    <div class="history-summary">${item.interpretation.substring(0, 120)}...</div>
                    <button class="btn btn-secondary" onclick='viewHistoryItem(${JSON.stringify(item).replace(/'/g, "&apos;")})' style="margin-top: 10px; padding: 8px 16px; font-size: 12px; width: auto;">
                        Посмотреть полностью
                    </button>
                `;
                listEl.appendChild(el);
            });
        }
    } catch (e) {
        console.error("Error fetching history:", e);
        listEl.innerHTML = "<p style='text-align: center; color: #ff1744;'>Ошибка при загрузке истории.</p>";
    }
}

// Preview historical layout item
function viewHistoryItem(item) {
    // Switch to layouts tab and render this historical layout
    switchTab("layouts", document.querySelector('.navbar .nav-item:first-child'));

    // Construct mock cards array in selectedCards
    selectedCards = item.cards.map(c => ({
        card: majorArcana.find(ma => ma.name_ru === c.name || ma.id === c.id),
        isUpright: c.is_upright
    }));
    currentLayout = item.layout_type;
    requiredCardsCount = item.layout_type === "one_card" ? 1 : 3;

    // Update selectors active state
    document.getElementById("opt-one").classList.toggle("active", currentLayout === "one_card");
    document.getElementById("opt-triplet").classList.toggle("active", currentLayout === "triplet");

    // Update slots and show text
    updateSlots();

    // Reconstruct data structure for renderReadingResult
    const data = {
        layout_id: item.id,
        layout_type: item.layout_type,
        cards: item.cards,
        is_unlocked: item.is_unlocked,
        interpretation: item.interpretation,
        interpretation_past: item.interpretation,
        interpretation_present: item.interpretation_present || "",
        interpretation_future: item.interpretation_future || ""
    };

    renderReadingResult(data);
}

// Stars Billing implementation via backend API
async function buyCoins(coins, stars) {
    closePaymentModal();
    showLoading(true, "Создаем счет на оплату...");

    try {
        const res = await fetch("/taro/api/create_invoice", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                tg_id: userId,
                coins_amount: coins,
                stars_amount: stars
            })
        });

        const data = await res.json();
        showLoading(false);

        if (res.ok && data.invoice_link) {
            // Open standard Telegram invoice window
            tg.openInvoice(data.invoice_link, async (status) => {
                if (status === "paid") {
                    tg.HapticFeedback.notificationOccurred("success");
                    alert("Оплата успешно проведена! Монеты начислены на ваш баланс.");
                    await fetchUserInfo();
                } else if (status === "failed") {
                    alert("Оплата не удалась. Попробуйте еще раз.");
                }
            });
        } else {
            alert(data.detail || "Не удалось создать счет. Убедитесь, что бот настроен верно.");
        }
    } catch (e) {
        showLoading(false);
        console.error("Error creating invoice:", e);
        alert("Ошибка сети при создании счета.");
    }
}

// Navigation Tabs Switch
function switchTab(tabId, el) {
    // Set tabs active class
    const tabs = document.querySelectorAll(".tab-content");
    tabs.forEach(t => t.classList.remove("active"));
    document.getElementById(`tab-${tabId}`).classList.add("active");

    // Set navbar items active class
    const navItems = document.querySelectorAll(".nav-item");
    navItems.forEach(item => item.classList.remove("active"));
    el.classList.add("active");

    // Tab specific triggers
    if (tabId === "history") {
        fetchHistory();
    }

    tg.HapticFeedback.impactOccurred("light");
}

// Copy referral link
function copyRefLink() {
    refLinkInput.select();
    refLinkInput.setSelectionRange(0, 99999);

    // Use navigator clipboard API or Fallback
    try {
        navigator.clipboard.writeText(refLinkInput.value);
        tg.HapticFeedback.notificationOccurred("success");
        alert("Ссылка успешно скопирована!");
    } catch (err) {
        alert("Пожалуйста, скопируйте ссылку вручную из поля ввода.");
    }
}

// Overlay Loading Control
function showLoading(show, text = "Загрузка...") {
    if (show) {
        loadingText.innerText = text;
        loadingOverlay.classList.add("active");
    } else {
        loadingOverlay.classList.remove("active");
    }
}

// Helper to replace markdown headers and bold texts to HTML tags
function formatMarkdownToHtml(markdown) {
    if (!markdown) return "";
    let html = markdown
        .replace(/### (.*?)\n/g, '<h4 style="margin: 12px 0 6px 0; color: var(--gold-light); font-size: 15px;">$1</h4>')
        .replace(/## (.*?)\n/g, '<h3 style="margin: 16px 0 8px 0; color: var(--gold); font-size: 17px; font-family: Playfair Display, serif;">$1</h3>')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\n/g, '<br>');
    return html;
}

// Payment Modal Actions
function openPaymentModal() {
    document.getElementById("payment-modal").classList.add("active");
}

function closePaymentModal() {
    document.getElementById("payment-modal").classList.remove("active");
}

// Fetch available card designs from backend
async function fetchDesigns() {
    try {
        const res = await fetch('/taro/api/designs');
        const data = await res.json();
        if (res.ok) {
            const selectEl = document.getElementById("design-select");
            if (selectEl) {
                selectEl.innerHTML = "";
                data.forEach(design => {
                    const opt = document.createElement("option");
                    opt.value = design;
                    if (design === "emoji") {
                        opt.innerText = "✨ Классический (Эмодзи)";
                    } else {
                        opt.innerText = "🎨 " + design.charAt(0).toUpperCase() + design.slice(1);
                    }
                    selectEl.appendChild(opt);
                });
                selectEl.value = selectedDesign;
            }
        }
    } catch (e) {
        console.error("Error fetching designs:", e);
    }
}

// Change card design theme
function changeDesign(val) {
    selectedDesign = val;
    localStorage.setItem("selected_design", val);
    renderDeck();
    updateSlots();
    if (window.Telegram && window.Telegram.WebApp) {
        window.Telegram.WebApp.HapticFeedback.notificationOccurred("success");
    }
}

// Get HTML image code for custom card design
function getCardImageHtml(card) {
    if (selectedDesign === "emoji") return "";
    const rotStyle = card.is_upright ? "" : "transform: rotate(180deg);";
    return `
        <div style="text-align: center; margin: 16px 0;">
            <img src="/taro/images/designs/${selectedDesign}/card_${card.id}.png" style="width: 130px; height: 210px; object-fit: cover; border-radius: 12px; border: 2.5px solid var(--gold); box-shadow: 0 8px 24px rgba(0,0,0,0.6); ${rotStyle}">
        </div>
    `;
}
