
"use strict";

/*
 * WORLD CHAIN EXPLORER
 * Educational demo only.
 * All addresses, transactions and hashes below are fictional.
 */

const blocks = [
  { height: 128, hash: "demo_8f31a2c9", transactions: 4, status: "Sample" },
  { height: 127, hash: "demo_7a20b1d8", transactions: 3, status: "Sample" },
  { height: 126, hash: "demo_6c19e0f7", transactions: 5, status: "Sample" },
  { height: 125, hash: "demo_5b08d9e6", transactions: 2, status: "Sample" },
  { height: 124, hash: "demo_4a97c8d5", transactions: 3, status: "Sample" }
];

const transactions = [
  { id: "demo-tx-001", from: "alice-demo", to: "bob-demo", amount: 25 },
  { id: "demo-tx-002", from: "charlie-demo", to: "alice-demo", amount: 12 },
  { id: "demo-tx-003", from: "bob-demo", to: "diana-demo", amount: 8 },
  { id: "demo-tx-004", from: "diana-demo", to: "charlie-demo", amount: 40 },
  { id: "demo-tx-005", from: "alice-demo", to: "diana-demo", amount: 15 },
  { id: "demo-tx-006", from: "bob-demo", to: "charlie-demo", amount: 6 }
];

const addresses = new Set(
  transactions.flatMap(tx => [tx.from, tx.to])
);

const elements = {
  height: document.getElementById("blockHeight"),
  txCount: document.getElementById("txCount"),
  addressCount: document.getElementById("addressCount"),
  blocks: document.getElementById("blocksTable"),
  transactions: document.getElementById("transactionsTable"),
  search: document.getElementById("searchInput")
};

function createCell(value, className = "") {
  const cell = document.createElement("td");
  cell.textContent = value;

  if (className) {
    cell.className = className;
  }

  return cell;
}

function renderBlocks() {
  elements.blocks.replaceChildren();

  blocks.forEach(block => {
    const row = document.createElement("tr");

    row.append(
      createCell(`#${block.height}`),
      createCell(block.hash, "hash"),
      createCell(String(block.transactions)),
      createCell(block.status, "success")
    );

    elements.blocks.appendChild(row);
  });
}

function renderTransactions(search = "") {
  elements.transactions.replaceChildren();

  const query = search.trim().toLowerCase();

  const filtered = transactions.filter(tx => {
    return [
      tx.id,
      tx.from,
      tx.to,
      String(tx.amount)
    ].some(value => value.toLowerCase().includes(query));
  });

  if (filtered.length === 0) {
    const row = document.createElement("tr");
    const cell = createCell("No matching demo transactions.");
    cell.colSpan = 5;
    row.appendChild(cell);
    elements.transactions.appendChild(row);
    return;
  }

  filtered.forEach(tx => {
    const row = document.createElement("tr");

    row.append(
      createCell(tx.id, "hash"),
      createCell(tx.from),
      createCell(tx.to),
      createCell(`${tx.amount} WRC-DEMO`, "amount"),
      createCell("Sample", "success")
    );

    elements.transactions.appendChild(row);
  });
}

function renderOverview() {
  elements.height.textContent = String(blocks[0].height);
  elements.txCount.textContent = String(transactions.length);
  elements.addressCount.textContent = String(addresses.size);
}

function initializeExplorer() {
  renderOverview();
  renderBlocks();
  renderTransactions();

  elements.search.addEventListener("input", event => {
    renderTransactions(event.target.value);
  });

  console.info("WORLD CHAIN Explorer initialized.");
  console.info("Notice: all displayed information is fictional demo data.");
}

initializeExplorer();
