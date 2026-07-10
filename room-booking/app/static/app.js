const roomSelect = document.getElementById("room-select");
const dateInput = document.getElementById("date-input");
const nameInput = document.getElementById("name-input");
const slotGrid = document.getElementById("slot-grid");
const bookButton = document.getElementById("book-button");
const form = document.getElementById("booking-form");
const messageBox = document.getElementById("message");

let selectedTime = null;

function todayISO() {
  return new Date().toISOString().slice(0, 10);
}

function showMessage(text, type) {
  messageBox.textContent = text;
  messageBox.className = `message ${type}`;
}

function clearMessage() {
  messageBox.className = "message hidden";
  messageBox.textContent = "";
}

async function loadRooms() {
  const response = await fetch("/api/rooms");
  const rooms = await response.json();
  roomSelect.innerHTML = rooms
    .map((room) => `<option value="${room.id}">${room.name}</option>`)
    .join("");
}

async function loadAvailability() {
  selectedTime = null;
  bookButton.disabled = true;

  const roomId = roomSelect.value;
  const date = dateInput.value;
  if (!roomId || !date) {
    slotGrid.innerHTML = `<p class="hint">Pick a room and date to see available slots.</p>`;
    return;
  }

  const response = await fetch(`/api/availability?room_id=${roomId}&date=${date}`);
  const data = await response.json();

  slotGrid.innerHTML = data.slots
    .map(
      (slot) => `
      <button
        type="button"
        class="slot-button ${slot.available ? "" : "booked"}"
        data-time="${slot.time}"
        ${slot.available ? "" : "disabled"}
      >${slot.time}${slot.available ? "" : " (booked)"}</button>
    `
    )
    .join("");
}

function handleSlotClick(event) {
  const button = event.target.closest(".slot-button");
  if (!button || button.disabled) return;

  slotGrid
    .querySelectorAll(".slot-button.selected")
    .forEach((el) => el.classList.remove("selected"));
  button.classList.add("selected");

  selectedTime = button.dataset.time;
  bookButton.disabled = false;
}

async function handleSubmit(event) {
  event.preventDefault();
  clearMessage();

  if (!selectedTime) {
    showMessage("Pick a time slot first.", "error");
    return;
  }

  const payload = {
    name: nameInput.value,
    room_id: Number(roomSelect.value),
    date: dateInput.value,
    time: selectedTime,
  };

  const response = await fetch("/api/bookings", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  const data = await response.json();

  if (!response.ok) {
    showMessage(data.detail || "Could not create booking.", "error");
    return;
  }

  showMessage(
    `Confirmed: ${data.room_name} on ${data.date} at ${data.time} for ${data.name}.`,
    "success"
  );
  nameInput.value = "";
  await loadAvailability();
}

roomSelect.addEventListener("change", loadAvailability);
dateInput.addEventListener("change", loadAvailability);
slotGrid.addEventListener("click", handleSlotClick);
form.addEventListener("submit", handleSubmit);

dateInput.value = todayISO();
loadRooms().then(loadAvailability);
