document.addEventListener("DOMContentLoaded", () => {
  const rowsContainer = document.getElementById("items-tbody");
  const addRowBtn = document.getElementById("add-row-btn");
  const grandTotalEl = document.getElementById("grand-total");
  const templateEl = document.getElementById("row-template");

  if (!rowsContainer || !addRowBtn || !grandTotalEl || !templateEl) return;

  function formatINR(num) {
    return "₹" + num.toFixed(2);
  }

  function recalcRow(row) {
    const select = row.querySelector(".product-select");
    const qtyInput = row.querySelector(".qty-input");
    const priceCell = row.querySelector(".unit-price");
    const stockCell = row.querySelector(".avail-stock");
    const lineTotalCell = row.querySelector(".line-total");

    const selectedOption = select.options[select.selectedIndex];
    const price =
      selectedOption && selectedOption.dataset.price
        ? parseFloat(selectedOption.dataset.price)
        : 0;
    const stock =
      selectedOption && selectedOption.dataset.stock
        ? parseInt(selectedOption.dataset.stock, 10)
        : 0;
    const qty = Math.max(0, parseInt(qtyInput.value, 10) || 0);

    priceCell.textContent = formatINR(price);
    stockCell.textContent =
      selectedOption && selectedOption.value ? String(stock) : "-";

    const lineTotal = price * qty;
    lineTotalCell.textContent = formatINR(lineTotal);
    return lineTotal;
  }

  function recalcAll() {
    let total = 0;
    rowsContainer.querySelectorAll("tr.item-row").forEach((row) => {
      total += recalcRow(row);
    });
    grandTotalEl.textContent = formatINR(total);
  }

  function attachRowEvents(row) {
    row.querySelector(".product-select").addEventListener("change", recalcAll);
    row.querySelector(".qty-input").addEventListener("input", recalcAll);
    const removeBtn = row.querySelector(".remove-row-btn");
    if (removeBtn) {
      removeBtn.addEventListener("click", () => {
        if (rowsContainer.querySelectorAll("tr.item-row").length > 1) {
          row.remove();
          recalcAll();
        }
      });
    }
  }

  function addNewRow() {
    const clone = templateEl.content.firstElementChild.cloneNode(true);
    rowsContainer.appendChild(clone);
    attachRowEvents(clone);
    recalcAll();
  }

  addRowBtn.addEventListener("click", addNewRow);
  addNewRow();
});
