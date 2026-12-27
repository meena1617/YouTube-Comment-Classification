function getVideoId() {
  const url = new URL(window.location.href);
  return url.searchParams.get("v");
}

// Send video ID to popup
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === "getVideoId") {
    sendResponse({ videoId: getVideoId() });
  }
});
