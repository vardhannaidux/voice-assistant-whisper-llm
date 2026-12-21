const languageNames = new Intl.DisplayNames(["en"], { type: "language" });

/** Whisper may return a name ("Hindi") or a code ("hi"). Voices use codes like "hi-IN". */
function findVoice(language: string): SpeechSynthesisVoice | undefined {
  const wanted = language.toLowerCase();
  return speechSynthesis.getVoices().find((voice) => {
    const code = voice.lang.split(/[-_]/)[0];
    return code === wanted || languageNames.of(code)?.toLowerCase() === wanted;
  });
}

export function speak(text: string, language: string | null) {
  stopSpeaking();
  const utterance = new SpeechSynthesisUtterance(text);
  const voice = language ? findVoice(language) : undefined;
  if (voice) {
    utterance.voice = voice;
    utterance.lang = voice.lang;
  }
  speechSynthesis.speak(utterance);
}

export function stopSpeaking() {
  speechSynthesis.cancel();
}
