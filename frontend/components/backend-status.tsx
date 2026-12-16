
"use client";

import { useEffect, useState } from "react";
import { checkBackendHealth } from "../utils/api";

export default function BackendStatus() {
  const [text, setText] = useState("Checking the connection...");

  useEffect(() => {
    let cancelled = false;

    checkBackendHealth().then((health) => {
      if (cancelled) return;

      setText(
        health.ok
          ? `Backend reachable: ${health.message}`
          : `Backend unreachable: ${health.message}`
      );
    });

    return () => {
      cancelled = true;
    };
  }, []);

  return <p>{text}</p>;
}
