import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11.16.0/dist/mermaid.esm.min.mjs";

mermaid.initialize({
  startOnLoad: false,
  theme: "neutral",
  themeVariables: {
    fontFamily: getComputedStyle(document.documentElement).fontFamily,
  },
});

await document.fonts.ready;
await mermaid.run();

for (const diagram of document.querySelectorAll(".mermaid[data-item-type-url]")) {
  const nodes = [];
  const walker = document.createTreeWalker(diagram, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    if (walker.currentNode.parentElement.closest("svg text") &&
        !walker.currentNode.parentElement.closest("a")) {
      nodes.push(walker.currentNode);
    }
  }
  for (const node of nodes) {
    const matches = [...node.textContent.matchAll(/\b(REQUEST|SUPPLY|AMEND|STATUS|RECEIPT)\b/g)];
    if (!matches.length) continue;
    const fragment = document.createDocumentFragment();
    let offset = 0;
    for (const match of matches) {
      fragment.append(node.textContent.slice(offset, match.index));
      const link = document.createElementNS("http://www.w3.org/2000/svg", "a");
      link.setAttribute("href", `${diagram.dataset.itemTypeUrl}#item-type-${match[0].toLowerCase()}`);
      link.setAttribute("class", "item-type");
      link.textContent = match[0];
      fragment.append(link);
      offset = match.index + match[0].length;
    }
    fragment.append(node.textContent.slice(offset));
    node.replaceWith(fragment);
  }
}
