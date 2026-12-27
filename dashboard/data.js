window.CAMPAIGN_DATA = {
 "campaign": {
  "title": "Sample campaign",
  "note": "All projects here are made up",
  "started_at": "2026-03-02T16:00:00Z",
  "as_of": "2026-03-03T01:20:00Z",
  "report_minutes": 45,
  "mode": "full",
  "cap": 12
 },
 "repos": {
  "trail-map": {
   "label": "Trail map site",
   "order": 0,
   "now": "Favourites are in review, and the coordinator is checking the faster map",
   "updated_at": "2026-03-03T01:08:00Z"
  },
  "recipe-box": {
   "label": "Recipe box app",
   "order": 1,
   "now": "Dry run of the photo test passed, preparing the one run on the unseen photos",
   "updated_at": "2026-03-03T01:01:00Z"
  },
  "library-api": {
   "label": "Library catalogue",
   "order": 2,
   "now": "Testing the way back from the new database",
   "updated_at": "2026-03-03T00:53:00Z"
  },
  "weather-widget": {
   "label": "Weather widget",
   "order": 3,
   "now": "Marking old forecasts, then the battery test",
   "updated_at": "2026-03-03T00:18:00Z"
  },
  "garden-planner": {
   "label": "Garden planner",
   "order": 4,
   "now": "",
   "updated_at": "2026-03-02T16:00:00Z"
  }
 },
 "items": {
  "TM1": {
   "repo": "trail-map",
   "title": "Fix the search box on small screens",
   "size": "S",
   "weight": 1,
   "status": "done",
   "agent": "",
   "effort": "",
   "reviewer": "",
   "prs": [
    "https://example.com/trail-map/pull/3"
   ],
   "ask": "",
   "note": "",
   "depends_on": [],
   "checks": {
    "1": {
     "text": "Search opens and closes on a phone",
     "done": true,
     "baseline": true,
     "evidence": "https://example.com/trail-map/pull/3"
    },
    "2": {
     "text": "Test added for the menu",
     "done": true,
     "baseline": true,
     "evidence": "https://example.com/trail-map/pull/3"
    }
   },
   "baseline": true,
   "updated_at": "2026-03-02T16:00:00Z"
  },
  "TM2": {
   "repo": "trail-map",
   "title": "Load the map in under two seconds",
   "size": "L",
   "weight": 8,
   "status": "merged_shared",
   "agent": "builder",
   "effort": "medium",
   "reviewer": "separate agent",
   "prs": [
    "https://example.com/trail-map/pull/12",
    "https://example.com/trail-map/pull/15"
   ],
   "ask": "",
   "note": "",
   "depends_on": [],
   "checks": {
    "1": {
     "text": "Loading time measured on the old page",
     "done": true,
     "at": "2026-03-02T16:34:00Z",
     "evidence": "https://example.com/trail-map/actions/runs/1201",
     "steps": [
      {
       "at": "2026-03-02T16:06:00Z",
       "to": 0.25
      },
      {
       "at": "2026-03-02T16:20:00Z",
       "to": 0.5
      }
     ]
    },
    "2": {
     "text": "Map tiles come from a cache",
     "done": true,
     "at": "2026-03-02T18:08:00Z",
     "evidence": "https://example.com/trail-map/pull/12",
     "steps": [
      {
       "at": "2026-03-02T16:40:00Z",
       "to": 0.25
      },
      {
       "at": "2026-03-02T17:15:00Z",
       "to": 0.5
      },
      {
       "at": "2026-03-02T17:40:00Z",
       "to": 0.75
      }
     ]
    },
    "3": {
     "text": "Slow phone loads the map in under two seconds",
     "done": true,
     "at": "2026-03-02T19:56:00Z",
     "evidence": "https://example.com/trail-map/actions/runs/1244",
     "steps": [
      {
       "at": "2026-03-02T18:10:00Z",
       "to": 0.25
      },
      {
       "at": "2026-03-02T18:50:00Z",
       "to": 0.5
      },
      {
       "at": "2026-03-02T19:25:00Z",
       "to": 0.75
      }
     ]
    },
    "4": {
     "text": "Hosted tests are green on the shared branch",
     "done": true,
     "at": "2026-03-02T23:50:00Z",
     "evidence": "https://example.com/trail-map/actions/runs/1290",
     "steps": [
      {
       "at": "2026-03-02T20:00:00Z",
       "to": 0.75
      }
     ]
    }
   },
   "updated_at": "2026-03-02T23:50:00Z",
   "risk": "high"
  },
  "TM3": {
   "repo": "trail-map",
   "title": "Save favourite trails without an account",
   "size": "M",
   "weight": 3,
   "status": "in_review",
   "agent": "builder",
   "effort": "medium",
   "reviewer": "separate agent",
   "prs": [
    "https://example.com/trail-map/pull/18"
   ],
   "ask": "",
   "note": "",
   "depends_on": [],
   "checks": {
    "1": {
     "text": "Favourites survive closing the browser",
     "done": true,
     "at": "2026-03-02T23:11:00Z",
     "evidence": "https://example.com/trail-map/pull/18",
     "steps": [
      {
       "at": "2026-03-02T20:10:00Z",
       "to": 0.25
      },
      {
       "at": "2026-03-02T22:45:00Z",
       "to": 0.5
      }
     ]
    },
    "2": {
     "text": "Works with storage switched off",
     "done": false,
     "steps": [
      {
       "at": "2026-03-02T22:50:00Z",
       "to": 0.25
      },
      {
       "at": "2026-03-02T23:20:00Z",
       "to": 0.5
      },
      {
       "at": "2026-03-03T00:40:00Z",
       "to": 0.75
      }
     ]
    },
    "3": {
     "text": "Help page explains where favourites are kept",
     "done": false,
     "steps": [
      {
       "at": "2026-03-03T00:20:00Z",
       "to": 0.5
      },
      {
       "at": "2026-03-03T00:41:00Z",
       "to": 0.75
      }
     ]
    }
   },
   "updated_at": "2026-03-03T00:41:00Z"
  },
  "TM4": {
   "repo": "trail-map",
   "title": "Choose the new trail colours",
   "size": "S",
   "weight": 1,
   "status": "needs_user",
   "agent": "builder",
   "effort": "medium",
   "reviewer": "separate agent",
   "prs": [
    "https://example.com/trail-map/pull/16"
   ],
   "ask": "Pick set A (earth tones) or set B (high contrast). I suggest B, because it is easier to read outdoors.",
   "note": "",
   "depends_on": [],
   "checks": {
    "1": {
     "text": "Two colour sets ready to compare",
     "done": true,
     "at": "2026-03-02T21:00:00Z",
     "evidence": "https://example.com/trail-map/pull/16",
     "steps": [
      {
       "at": "2026-03-02T20:20:00Z",
       "to": 0.5
      }
     ]
    },
    "2": {
     "text": "One set chosen and in use",
     "done": false
    }
   },
   "updated_at": "2026-03-02T21:00:00Z"
  },
  "RB1": {
   "repo": "recipe-box",
   "title": "Import recipes from a photo",
   "size": "L",
   "weight": 8,
   "status": "in_progress",
   "agent": "builder",
   "effort": "high",
   "reviewer": "separate agent",
   "prs": [
    "https://example.com/recipe-box/pull/7",
    "https://example.com/recipe-box/pull/11"
   ],
   "ask": "",
   "note": "",
   "depends_on": [],
   "checks": {
    "1": {
     "text": "Forty sample photos collected, half set aside unseen",
     "done": true,
     "at": "2026-03-02T16:52:00Z",
     "evidence": "https://example.com/recipe-box/pull/7",
     "steps": [
      {
       "at": "2026-03-02T16:10:00Z",
       "to": 0.25
      },
      {
       "at": "2026-03-02T16:35:00Z",
       "to": 0.5
      }
     ]
    },
    "2": {
     "text": "Ingredients read correctly on the open half, 90% or better",
     "done": true,
     "at": "2026-03-02T22:52:00Z",
     "evidence": "https://example.com/recipe-box/actions/runs/881",
     "steps": [
      {
       "at": "2026-03-02T17:00:00Z",
       "to": 0.25
      },
      {
       "at": "2026-03-02T18:30:00Z",
       "to": 0.5
      },
      {
       "at": "2026-03-02T22:35:00Z",
       "to": 0.75
      }
     ]
    },
    "3": {
     "text": "One run on the unseen half, reported as it comes out",
     "done": false,
     "steps": [
      {
       "at": "2026-03-02T23:00:00Z",
       "to": 0.25
      },
      {
       "at": "2026-03-03T00:20:00Z",
       "to": 0.5
      }
     ]
    },
    "4": {
     "text": "Import button is in the app",
     "done": false,
     "steps": [
      {
       "at": "2026-03-03T00:25:00Z",
       "to": 0.25
      }
     ]
    }
   },
   "updated_at": "2026-03-03T00:25:00Z",
   "search": {
    "owner": "builder",
    "metric": "Photo import time (ms)",
    "direction": "min",
    "harness": "https://example.org/import",
    "constraints": "Preserve all recipe fields",
    "attempts": {
     "b": {
      "worker": "candidateb",
      "branch": "photo/b",
      "item": "RB1",
      "at": "2026-03-03T01:12:00Z",
      "ended": "2026-03-03T01:12:00Z",
      "seed": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "decision": "reset",
      "replacement": "c"
     },
     "c": {
      "worker": "candidatec",
      "branch": "photo/c",
      "item": "RB1",
      "at": "2026-03-03T01:12:00Z",
      "ended": "2026-03-03T01:12:00Z",
      "seed": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "fresh_from": "b",
      "target": 400
     }
    },
    "results": [
     {
      "at": "2026-03-03T01:12:00Z",
      "attempt": null,
      "judge": "hub",
      "commit": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "evidence": "https://example.org/tests/a",
      "score": 520
     },
     {
      "at": "2026-03-03T01:12:00Z",
      "attempt": "b",
      "judge": "hub",
      "commit": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
      "evidence": "https://example.org/tests/b",
      "score": 530,
      "tokens": 4000
     },
     {
      "at": "2026-03-03T01:12:00Z",
      "attempt": "c",
      "judge": "hub",
      "commit": "cccccccccccccccccccccccccccccccccccccccc",
      "evidence": "https://example.org/tests/c",
      "score": 420,
      "tokens": 6000
     }
    ],
    "reviews": [
     {
      "at": "2026-03-03T01:12:00Z",
      "attempt": "b",
      "judge": "hub",
      "reason": "Repeated cache size sweeps",
      "calibrated": "yes",
      "repeating": "yes",
      "decision": "reset"
     }
    ]
   }
  },
  "RB2": {
   "repo": "recipe-box",
   "title": "Scale a recipe to any number of people",
   "size": "M",
   "weight": 3,
   "status": "done",
   "agent": "builder",
   "effort": "medium",
   "reviewer": "separate agent",
   "prs": [
    "https://example.com/recipe-box/pull/8"
   ],
   "ask": "",
   "note": "",
   "depends_on": [],
   "checks": {
    "1": {
     "text": "Amounts scale for 1 to 50 people",
     "done": true,
     "at": "2026-03-02T17:28:00Z",
     "evidence": "https://example.com/recipe-box/pull/8",
     "steps": [
      {
       "at": "2026-03-02T16:15:00Z",
       "to": 0.25
      },
      {
       "at": "2026-03-02T16:50:00Z",
       "to": 0.5
      },
      {
       "at": "2026-03-02T17:10:00Z",
       "to": 0.75
      }
     ]
    },
    "2": {
     "text": "Fractions read naturally, such as 1 1/2",
     "done": true,
     "at": "2026-03-02T17:36:00Z",
     "evidence": "https://example.com/recipe-box/pull/8",
     "steps": [
      {
       "at": "2026-03-02T16:52:00Z",
       "to": 0.5
      },
      {
       "at": "2026-03-02T17:11:00Z",
       "to": 0.75
      }
     ]
    },
    "3": {
     "text": "Hosted tests are green",
     "done": true,
     "at": "2026-03-02T17:59:00Z",
     "evidence": "https://example.com/recipe-box/actions/runs/842",
     "steps": [
      {
       "at": "2026-03-02T17:37:00Z",
       "to": 0.75
      }
     ]
    }
   },
   "verified_at": "2026-03-02T18:13:00Z",
   "updated_at": "2026-03-02T18:13:00Z",
   "verification": {
    "commit": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "tests": "https://example.com/recipe-box/pull/8#tests",
    "merge": "https://example.com/recipe-box/pull/8#merge",
    "review": "https://example.com/recipe-box/pull/8#review"
   }
  },
  "RB3": {
   "repo": "recipe-box",
   "title": "Print a recipe on one page",
   "size": "S",
   "weight": 1,
   "status": "done",
   "agent": "builder",
   "effort": "medium",
   "reviewer": "separate agent",
   "prs": [
    "https://example.com/recipe-box/pull/13"
   ],
   "ask": "",
   "note": "",
   "depends_on": [],
   "checks": {
    "1": {
     "text": "Prints on one page in three browsers",
     "done": true,
     "at": "2026-03-02T23:26:00Z",
     "evidence": "https://example.com/recipe-box/pull/13",
     "steps": [
      {
       "at": "2026-03-02T22:54:00Z",
       "to": 0.25
      },
      {
       "at": "2026-03-02T23:10:00Z",
       "to": 0.75
      }
     ]
    },
    "2": {
     "text": "Photo is left out when there is no room",
     "done": true,
     "at": "2026-03-02T23:26:00Z",
     "evidence": "https://example.com/recipe-box/pull/13",
     "steps": [
      {
       "at": "2026-03-02T23:10:00Z",
       "to": 0.75
      }
     ]
    }
   },
   "verified_at": "2026-03-02T23:42:00Z",
   "updated_at": "2026-03-02T23:42:00Z",
   "verification": {
    "commit": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "tests": "https://example.com/recipe-box/pull/13#tests",
    "merge": "https://example.com/recipe-box/pull/13#merge",
    "review": "https://example.com/recipe-box/pull/13#review"
   }
  },
  "RB4": {
   "repo": "recipe-box",
   "title": "Share a recipe by link",
   "size": "M",
   "weight": 3,
   "status": "todo",
   "agent": "",
   "effort": "",
   "reviewer": "",
   "prs": [],
   "ask": "",
   "note": "",
   "depends_on": [
    "RB1"
   ],
   "checks": {
    "1": {
     "text": "Link opens without an account",
     "done": false
    },
    "2": {
     "text": "Owner can switch the link off",
     "done": false
    }
   },
   "updated_at": "2026-03-02T16:00:00Z"
  },
  "LC1": {
   "repo": "library-api",
   "title": "Move the catalogue to the new database",
   "size": "L",
   "weight": 8,
   "status": "in_progress",
   "agent": "builder",
   "effort": "high",
   "reviewer": "separate agent",
   "prs": [
    "https://example.com/library-api/pull/21",
    "https://example.com/library-api/pull/24"
   ],
   "ask": "",
   "note": "",
   "depends_on": [],
   "checks": {
    "1": {
     "text": "Copy of the catalogue moved with no lost records",
     "done": true,
     "at": "2026-03-02T18:45:00Z",
     "evidence": "https://example.com/library-api/pull/21",
     "steps": [
      {
       "at": "2026-03-02T16:12:00Z",
       "to": 0.25
      },
      {
       "at": "2026-03-02T17:20:00Z",
       "to": 0.5
      },
      {
       "at": "2026-03-02T18:20:00Z",
       "to": 0.75
      }
     ]
    },
    "2": {
     "text": "All 64 old queries give the same answer",
     "done": true,
     "at": "2026-03-02T23:29:00Z",
     "evidence": "https://example.com/library-api/actions/runs/3310",
     "steps": [
      {
       "at": "2026-03-02T18:50:00Z",
       "to": 0.25
      },
      {
       "at": "2026-03-02T19:50:00Z",
       "to": 0.5
      },
      {
       "at": "2026-03-02T23:05:00Z",
       "to": 0.75
      }
     ]
    },
    "3": {
     "text": "Way back tested, from new to old",
     "done": false,
     "steps": [
      {
       "at": "2026-03-02T23:35:00Z",
       "to": 0.25
      },
      {
       "at": "2026-03-03T00:50:00Z",
       "to": 0.5
      }
     ]
    },
    "4": {
     "text": "Peak load test passes twice",
     "done": false,
     "steps": [
      {
       "at": "2026-03-03T00:52:00Z",
       "to": 0.25
      }
     ]
    }
   },
   "updated_at": "2026-03-03T00:52:00Z"
  },
  "LC2": {
   "repo": "library-api",
   "title": "Find books by partial title",
   "size": "M",
   "weight": 3,
   "status": "done",
   "agent": "builder",
   "effort": "medium",
   "reviewer": "separate agent",
   "prs": [
    "https://example.com/library-api/pull/22"
   ],
   "ask": "",
   "note": "",
   "depends_on": [],
   "checks": {
    "1": {
     "text": "Partial titles find the right book in 50 test searches",
     "done": true,
     "at": "2026-03-02T18:22:00Z",
     "evidence": "https://example.com/library-api/pull/22",
     "steps": [
      {
       "at": "2026-03-02T16:20:00Z",
       "to": 0.25
      },
      {
       "at": "2026-03-02T17:05:00Z",
       "to": 0.5
      },
      {
       "at": "2026-03-02T17:50:00Z",
       "to": 0.75
      }
     ]
    },
    "2": {
     "text": "Answers come back in under 200 ms",
     "done": true,
     "at": "2026-03-02T18:22:00Z",
     "evidence": "https://example.com/library-api/actions/runs/3275",
     "steps": [
      {
       "at": "2026-03-02T17:50:00Z",
       "to": 0.75
      }
     ]
    }
   },
   "verified_at": "2026-03-02T18:36:00Z",
   "updated_at": "2026-03-02T18:36:00Z",
   "verification": {
    "commit": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "tests": "https://example.com/library-api/pull/22#tests",
    "merge": "https://example.com/library-api/pull/22#merge",
    "review": "https://example.com/library-api/pull/22#review"
   }
  },
  "LC3": {
   "repo": "library-api",
   "title": "Turn on the monthly report",
   "size": "S",
   "weight": 1,
   "status": "blocked",
   "agent": "builder",
   "effort": "medium",
   "reviewer": "separate agent",
   "prs": [
    "https://example.com/library-api/pull/23"
   ],
   "ask": "The mail service refuses the test account. Its owner has to switch sending on.",
   "note": "",
   "depends_on": [],
   "checks": {
    "1": {
     "text": "Report matches a hand count for one month",
     "done": true,
     "at": "2026-03-02T19:38:00Z",
     "evidence": "https://example.com/library-api/pull/23",
     "steps": [
      {
       "at": "2026-03-02T19:00:00Z",
       "to": 0.5
      }
     ]
    },
    "2": {
     "text": "First report is sent",
     "done": false,
     "steps": [
      {
       "at": "2026-03-02T19:39:00Z",
       "to": 0.75
      }
     ]
    }
   },
   "updated_at": "2026-03-02T19:39:00Z"
  },
  "WW1": {
   "repo": "weather-widget",
   "title": "Show the forecast without a connection",
   "size": "M",
   "weight": 3,
   "status": "in_progress",
   "agent": "builder",
   "effort": "medium",
   "reviewer": "separate agent",
   "prs": [
    "https://example.com/weather-widget/pull/5"
   ],
   "ask": "",
   "note": "",
   "depends_on": [],
   "checks": {
    "1": {
     "text": "Last forecast is kept for a day",
     "done": true,
     "at": "2026-03-03T00:08:00Z",
     "evidence": "https://example.com/weather-widget/pull/5",
     "steps": [
      {
       "at": "2026-03-02T23:20:00Z",
       "to": 0.25
      },
      {
       "at": "2026-03-02T23:50:00Z",
       "to": 0.75
      }
     ]
    },
    "2": {
     "text": "Old forecast is clearly marked as old",
     "done": false,
     "steps": [
      {
       "at": "2026-03-03T00:10:00Z",
       "to": 0.25
      },
      {
       "at": "2026-03-03T00:55:00Z",
       "to": 0.5
      }
     ]
    },
    "3": {
     "text": "Battery use unchanged over eight hours",
     "done": false,
     "steps": [
      {
       "at": "2026-03-03T01:00:00Z",
       "to": 0.25
      }
     ]
    }
   },
   "updated_at": "2026-03-03T01:00:00Z"
  },
  "WW2": {
   "repo": "weather-widget",
   "title": "Add wind and rain to the small size",
   "size": "S",
   "weight": 1,
   "status": "todo",
   "agent": "",
   "effort": "",
   "reviewer": "",
   "prs": [],
   "ask": "",
   "note": "",
   "depends_on": [],
   "checks": {
    "1": {
     "text": "Fits the smallest screen",
     "done": false
    },
    "2": {
     "text": "Readable in dark mode",
     "done": false
    }
   },
   "updated_at": "2026-03-02T16:00:00Z"
  },
  "WW3": {
   "repo": "weather-widget",
   "title": "Publish version 2",
   "size": "S",
   "weight": 1,
   "status": "todo",
   "agent": "",
   "effort": "",
   "reviewer": "",
   "prs": [],
   "ask": "",
   "note": "",
   "depends_on": [
    "WW1",
    "WW2"
   ],
   "checks": {
    "1": {
     "text": "Release notes ready",
     "done": false
    },
    "2": {
     "text": "Owner publishes the release",
     "done": false
    }
   },
   "updated_at": "2026-03-02T16:00:00Z"
  },
  "GP1": {
   "repo": "garden-planner",
   "title": "Plan a bed by dragging plants",
   "size": "L",
   "weight": 8,
   "status": "todo",
   "agent": "",
   "effort": "",
   "reviewer": "",
   "prs": [],
   "ask": "",
   "note": "",
   "depends_on": [],
   "checks": {
    "1": {
     "text": "Plants snap to the grid",
     "done": false
    },
    "2": {
     "text": "Undo works for 20 steps",
     "done": false
    },
    "3": {
     "text": "Works with a keyboard alone",
     "done": false
    }
   },
   "updated_at": "2026-03-02T16:00:00Z"
  },
  "GP2": {
   "repo": "garden-planner",
   "title": "Frost warnings by postcode",
   "size": "M",
   "weight": 3,
   "status": "todo",
   "agent": "",
   "effort": "",
   "reviewer": "",
   "prs": [],
   "ask": "",
   "note": "",
   "depends_on": [],
   "checks": {
    "1": {
     "text": "Warnings match the public frost map for 30 places",
     "done": false
    },
    "2": {
     "text": "Can be switched off",
     "done": false
    }
   },
   "updated_at": "2026-03-02T16:00:00Z"
  }
 },
 "log": [
  {
   "at": "2026-03-02T16:04:00Z",
   "repo": "",
   "text": "Campaign started with four leads. Garden planner waits for a free slot",
   "link": ""
  },
  {
   "at": "2026-03-02T16:12:00Z",
   "repo": "library-api",
   "text": "Builder started on the database move",
   "link": ""
  },
  {
   "at": "2026-03-02T16:34:00Z",
   "repo": "trail-map",
   "text": "Old page measured: 5.8 seconds on a slow phone",
   "link": "https://example.com/trail-map/actions/runs/1201"
  },
  {
   "at": "2026-03-02T16:52:00Z",
   "repo": "recipe-box",
   "text": "Sample photos collected, and half are sealed",
   "link": "https://example.com/recipe-box/pull/7"
  },
  {
   "at": "2026-03-02T17:10:00Z",
   "repo": "recipe-box",
   "text": "Recipe scaling is ready for review",
   "link": "https://example.com/recipe-box/pull/8"
  },
  {
   "at": "2026-03-02T17:15:00Z",
   "repo": "trail-map",
   "text": "Tile cache built, tests running",
   "link": ""
  },
  {
   "at": "2026-03-02T17:28:00Z",
   "repo": "recipe-box",
   "text": "Recipe scaling passed its review",
   "link": "https://example.com/recipe-box/pull/8"
  },
  {
   "at": "2026-03-02T17:50:00Z",
   "repo": "library-api",
   "text": "Partial title search opened as a pull request",
   "link": "https://example.com/library-api/pull/22"
  },
  {
   "at": "2026-03-02T18:08:00Z",
   "repo": "trail-map",
   "text": "Tile cache reviewed and merged",
   "link": "https://example.com/trail-map/pull/12"
  },
  {
   "at": "2026-03-02T18:13:00Z",
   "repo": "recipe-box",
   "text": "Recipe scaling checked a second time and finished",
   "link": "https://example.com/recipe-box/pull/8"
  },
  {
   "at": "2026-03-02T18:22:00Z",
   "repo": "library-api",
   "text": "Partial title search merged",
   "link": "https://example.com/library-api/pull/22"
  },
  {
   "at": "2026-03-02T18:45:00Z",
   "repo": "library-api",
   "text": "All records moved in the copy, none lost",
   "link": "https://example.com/library-api/pull/21"
  },
  {
   "at": "2026-03-02T19:25:00Z",
   "repo": "trail-map",
   "text": "Slow phone test running on the shared queue",
   "link": ""
  },
  {
   "at": "2026-03-02T19:39:00Z",
   "repo": "library-api",
   "text": "Report is ready, but the mail service refuses the test account",
   "link": "https://example.com/library-api/pull/23"
  },
  {
   "at": "2026-03-02T19:56:00Z",
   "repo": "trail-map",
   "text": "Map loads in 1.7 seconds on a slow phone",
   "link": "https://example.com/trail-map/actions/runs/1244"
  },
  {
   "at": "2026-03-02T20:22:00Z",
   "repo": "recipe-box",
   "text": "Photo reading at 84% on the open half, target 90%",
   "link": ""
  },
  {
   "at": "2026-03-02T21:00:00Z",
   "repo": "trail-map",
   "text": "Two colour sets are ready for you to compare",
   "link": "https://example.com/trail-map/pull/16"
  },
  {
   "at": "2026-03-02T21:06:00Z",
   "repo": "",
   "text": "Usage limit reached. All branches are pushed, and a restart is set for the reset",
   "link": ""
  },
  {
   "at": "2026-03-02T22:32:00Z",
   "repo": "",
   "text": "Limit reset. All leads are back, checked one by one",
   "link": ""
  },
  {
   "at": "2026-03-02T22:35:00Z",
   "repo": "recipe-box",
   "text": "Photo reading at 92% on the open half",
   "link": "https://example.com/recipe-box/actions/runs/881"
  },
  {
   "at": "2026-03-02T22:52:00Z",
   "repo": "recipe-box",
   "text": "Photo reading passed its review",
   "link": "https://example.com/recipe-box/pull/11"
  },
  {
   "at": "2026-03-02T23:11:00Z",
   "repo": "trail-map",
   "text": "Favourites survive closing the browser",
   "link": "https://example.com/trail-map/pull/18"
  },
  {
   "at": "2026-03-02T23:26:00Z",
   "repo": "recipe-box",
   "text": "One-page printing merged",
   "link": "https://example.com/recipe-box/pull/13"
  },
  {
   "at": "2026-03-02T23:29:00Z",
   "repo": "library-api",
   "text": "All 64 old queries give the same answer",
   "link": "https://example.com/library-api/actions/runs/3310"
  },
  {
   "at": "2026-03-02T23:50:00Z",
   "repo": "trail-map",
   "text": "Shared branch is green with the faster map",
   "link": "https://example.com/trail-map/actions/runs/1290"
  },
  {
   "at": "2026-03-03T00:08:00Z",
   "repo": "weather-widget",
   "text": "Forecast is kept for a day",
   "link": "https://example.com/weather-widget/pull/5"
  },
  {
   "at": "2026-03-03T00:20:00Z",
   "repo": "recipe-box",
   "text": "Test for the unseen photos dry-run on open photos, inputs match",
   "link": ""
  },
  {
   "at": "2026-03-03T00:40:00Z",
   "repo": "trail-map",
   "text": "Favourites are ready for review, reviewer assigned",
   "link": "https://example.com/trail-map/pull/18"
  },
  {
   "at": "2026-03-03T01:01:00Z",
   "repo": "recipe-box",
   "text": "Import button started",
   "link": ""
  }
 ],
 "agents": {
  "hub": {
   "repo": "",
   "role": "coordinator",
   "item": "",
   "doing": "Checking TM2 against its pull request and test run",
   "model": "Large model",
   "effort": "medium",
   "started_at": "2026-03-02T16:00:00Z",
   "updated_at": "2026-03-03T01:16:00Z"
  },
  "trail-lead": {
   "repo": "trail-map",
   "role": "lead",
   "item": "",
   "doing": "Merging and planning the colour change",
   "model": "Large model",
   "effort": "medium",
   "started_at": "2026-03-02T16:02:00Z",
   "updated_at": "2026-03-03T01:11:00Z"
  },
  "trail-review-3": {
   "repo": "trail-map",
   "role": "reviewer",
   "item": "TM3",
   "doing": "Reviewing the favourites pull request",
   "model": "Large model",
   "effort": "medium",
   "started_at": "2026-03-03T00:42:00Z",
   "updated_at": "2026-03-03T01:10:00Z"
  },
  "recipe-lead": {
   "repo": "recipe-box",
   "role": "lead",
   "item": "",
   "doing": "Preparing the one run on the unseen photos",
   "model": "Large model",
   "effort": "medium",
   "started_at": "2026-03-02T16:03:00Z",
   "updated_at": "2026-03-03T01:01:00Z"
  },
  "recipe-build-6": {
   "repo": "recipe-box",
   "role": "builder",
   "item": "RB1",
   "doing": "Import button",
   "model": "Large model",
   "effort": "high",
   "started_at": "2026-03-03T00:25:00Z",
   "updated_at": "2026-03-03T01:03:00Z"
  },
  "library-lead": {
   "repo": "library-api",
   "role": "lead",
   "item": "",
   "doing": "Splitting the load test into two parts",
   "model": "Large model",
   "effort": "medium",
   "started_at": "2026-03-02T16:03:00Z",
   "updated_at": "2026-03-03T01:06:00Z"
  },
  "library-build-4": {
   "repo": "library-api",
   "role": "builder",
   "item": "LC1",
   "doing": "Testing the way back from the new database",
   "model": "Large model",
   "effort": "high",
   "started_at": "2026-03-02T23:35:00Z",
   "updated_at": "2026-03-03T00:59:00Z"
  },
  "library-build-5": {
   "repo": "library-api",
   "role": "builder",
   "item": "LC1",
   "doing": "Peak load test",
   "model": "Large model",
   "effort": "medium",
   "started_at": "2026-03-03T00:52:00Z",
   "updated_at": "2026-03-03T01:08:00Z"
  },
  "weather-lead": {
   "repo": "weather-widget",
   "role": "lead",
   "item": "WW1",
   "doing": "Marking old forecasts",
   "model": "Small model",
   "effort": "medium",
   "started_at": "2026-03-02T22:55:00Z",
   "updated_at": "2026-03-03T00:18:00Z"
  },
  "recipe-build-5": {
   "repo": "recipe-box",
   "role": "builder",
   "item": "RB3",
   "doing": "One-page printing",
   "model": "Large model",
   "effort": "medium",
   "started_at": "2026-03-02T22:54:00Z",
   "updated_at": "2026-03-02T23:26:00Z",
   "stopped_at": "2026-03-02T23:26:00Z"
  }
 },
 "usage": {
  "window": {
   "label": "5-hour limit",
   "unit": "%",
   "order": 0,
   "resets_at": "2026-03-03T03:30:00Z",
   "readings": [
    {
     "at": "2026-03-02T16:00:00Z",
     "value": 4
    },
    {
     "at": "2026-03-02T16:45:00Z",
     "value": 15
    },
    {
     "at": "2026-03-02T17:30:00Z",
     "value": 31
    },
    {
     "at": "2026-03-02T18:15:00Z",
     "value": 49
    },
    {
     "at": "2026-03-02T19:00:00Z",
     "value": 63
    },
    {
     "at": "2026-03-02T19:45:00Z",
     "value": 78
    },
    {
     "at": "2026-03-02T20:30:00Z",
     "value": 91
    },
    {
     "at": "2026-03-02T21:06:00Z",
     "value": 100
    },
    {
     "at": "2026-03-02T22:30:00Z",
     "value": 0
    },
    {
     "at": "2026-03-02T23:00:00Z",
     "value": 9
    },
    {
     "at": "2026-03-02T23:45:00Z",
     "value": 26
    },
    {
     "at": "2026-03-03T00:30:00Z",
     "value": 38
    },
    {
     "at": "2026-03-03T01:10:00Z",
     "value": 47
    }
   ]
  },
  "week": {
   "label": "Weekly limit",
   "unit": "%",
   "order": 1,
   "resets_at": "2026-03-06T10:00:00Z",
   "readings": [
    {
     "at": "2026-03-02T16:00:00Z",
     "value": 10
    },
    {
     "at": "2026-03-02T17:30:00Z",
     "value": 14
    },
    {
     "at": "2026-03-02T19:00:00Z",
     "value": 19
    },
    {
     "at": "2026-03-02T21:06:00Z",
     "value": 25
    },
    {
     "at": "2026-03-02T22:30:00Z",
     "value": 25
    },
    {
     "at": "2026-03-02T23:45:00Z",
     "value": 29
    },
    {
     "at": "2026-03-03T01:10:00Z",
     "value": 33
    }
   ]
  },
  "tokens": {
   "label": "Tokens",
   "unit": "tokens",
   "order": 2,
   "readings": [
    {
     "at": "2026-03-02T16:00:00Z",
     "value": 0
    },
    {
     "at": "2026-03-02T17:30:00Z",
     "value": 5200000
    },
    {
     "at": "2026-03-02T19:00:00Z",
     "value": 11900000
    },
    {
     "at": "2026-03-02T21:06:00Z",
     "value": 18400000
    },
    {
     "at": "2026-03-02T22:30:00Z",
     "value": 18400000
    },
    {
     "at": "2026-03-02T23:45:00Z",
     "value": 23900000
    },
    {
     "at": "2026-03-03T01:10:00Z",
     "value": 28700000
    }
   ]
  }
 }
};
