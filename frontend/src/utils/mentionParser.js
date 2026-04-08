export function mentionParser(text) {
  if (!text) {
    return [];
  }

  const regex = /@([a-zA-Z0-9_]+)/g;
  const mentions = [];
  let match = regex.exec(text);

  while (match) {
    mentions.push(match[1]);
    match = regex.exec(text);
  }

  return mentions;
}
