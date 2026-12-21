import { useEffect, useRef, useState } from "react";

const MAX_RECORDING_MS = 60_000;

/** Records the microphone and passes the finished audio to onFinish. */
export function useRecorder(onFinish: (audio: Blob) => void) {
  const [isRecording, setIsRecording] = useState(false);
  const recorderRef = useRef<MediaRecorder | null>(null);

  async function start() {
    if (!navigator.mediaDevices) {
      throw new Error("This browser can't record here. Open the site over HTTPS or on localhost.");
    }
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true }).catch(() => {
      throw new Error("Can't use the microphone. Allow access in your browser and try again.");
    });
    const recorder = new MediaRecorder(stream);
    const chunks: Blob[] = [];
    const timer = setTimeout(() => recorder.stop(), MAX_RECORDING_MS);

    recorder.ondataavailable = (event) => chunks.push(event.data);
    recorder.onstop = () => {
      clearTimeout(timer);
      stream.getTracks().forEach((track) => track.stop());
      setIsRecording(false);
      onFinish(new Blob(chunks, { type: recorder.mimeType }));
    };
    recorder.start();
    recorderRef.current = recorder;
    setIsRecording(true);
  }

  function stop() {
    if (recorderRef.current?.state === "recording") recorderRef.current.stop();
  }

  // Turn the microphone off if the page component is removed.
  useEffect(() => () => recorderRef.current?.stream.getTracks().forEach((t) => t.stop()), []);

  return { isRecording, start, stop };
}
