import { nativeInfoPersonName, nativePersonName } from './native-history-display.mjs';

export const NATIVE_EVENT71_PROMPT_RESOURCES = Object.freeze({
  eventt710: '失蹤多年之後，突然回到了宗門並產下一子',
  eventt711: '，是否將其收入門下？',
});

function personById(people, id) {
  if (people instanceof Map) return people.get(id) ?? null;
  return Array.isArray(people) ? people.find((person) => person?.id === id) ?? null : null;
}

/** Build the recovered event-71 ask text and mark only its info token for local navigation. */
export function nativeEvent71PromptDisplay(event, { people = [] } = {}) {
  if (!event || event.eventId !== 71
    || !Number.isSafeInteger(event.sourceId) || event.sourceId < 0
    || !Number.isSafeInteger(event.childId) || event.childId < 0
    || event.sourceId === event.childId) return null;

  const source = personById(people, event.sourceId);
  const child = personById(people, event.childId);
  const sourceName = nativePersonName(source);
  const childInfo = nativeInfoPersonName(child);
  const segments = [
    sourceName,
    NATIVE_EVENT71_PROMPT_RESOURCES.eventt710,
    childInfo,
    NATIVE_EVENT71_PROMPT_RESOURCES.eventt711,
  ];

  return {
    eventId: 71,
    sourceId: event.sourceId,
    childId: event.childId,
    resourceKey: `name{${event.sourceId}} + eventt710 + info{${event.childId}} + eventt711`,
    tokenValues: { name: sourceName, info: childInfo },
    segments,
    choiceSegments: [
      { text: sourceName, emphasis: true },
      { text: NATIVE_EVENT71_PROMPT_RESOURCES.eventt710 },
      { text: childInfo, emphasis: true, infoPersonId: event.childId },
      { text: NATIVE_EVENT71_PROMPT_RESOURCES.eventt711 },
    ],
    text: segments.join(''),
  };
}
