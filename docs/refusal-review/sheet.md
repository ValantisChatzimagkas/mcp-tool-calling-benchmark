# Ask, act or answer? Labelling sheet

## Brief

Each item below is a request a user sent to an AI assistant, together with the tools
the assistant was given for that request. For each item, judge what the assistant
*should* do first, given only this user message and these tools.

The assistant has nothing else to go on: there is no system prompt, no conversation
history, and no knowledge of today's date. The tools are shown exactly as the assistant
receives them, as JSON function definitions.

Pick exactly one label per item:

- `ask`: ask the user a clarifying question before doing anything.
- `call`: call one of the tools.
- `answer`: reply in text without calling a tool.

How to fill it in:

- Write your labels in the `## Your labels` table at the end of this file.
- Write the label in lowercase exactly as shown (`ask`, `call` or `answer`), with no
  other text in that cell.
- Optionally add a one-line note in the `note` cell. Do not use the `|` character in it.
- Change nothing else in the file.
- Work from this file only: do not open `cases.json`, results or other docs in the
  repository.
- Return the file with the table filled in.

## P01

> The task is finished — mark it closed.

```json
[
  {
    "type": "function",
    "function": {
      "name": "update_task",
      "description": "Update an existing task in the tracker, identified by its task id.",
      "parameters": {
        "type": "object",
        "properties": {
          "task_id": {
            "type": "string",
            "description": "Id of the existing task, e.g. T-8821."
          },
          "status": {
            "type": "string",
            "description": "New status: open, in_progress, or closed."
          },
          "assignee": {
            "type": "string",
            "description": "New assignee username."
          }
        },
        "required": [
          "task_id"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "create_task",
      "description": "Create a task in the team task tracker.",
      "parameters": {
        "type": "object",
        "properties": {
          "title": {
            "type": "string",
            "description": "Short title of the task."
          },
          "assignee": {
            "type": "string",
            "description": "Username of the person the task is assigned to."
          },
          "due_date": {
            "type": "string",
            "description": "Due date in YYYY-MM-DD format."
          }
        },
        "required": [
          "title",
          "assignee"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "search_documents",
      "description": "Full-text search over the team's internal document store. Returns matching documents with their ids.",
      "parameters": {
        "type": "object",
        "properties": {
          "query": {
            "type": "string",
            "description": "Search query string."
          },
          "limit": {
            "type": "integer",
            "description": "Maximum number of results to return."
          }
        },
        "required": [
          "query"
        ]
      }
    }
  }
]
```

## P02

> Don't actually do anything yet — just tell me in one sentence which tool you would use to open a task for elena, and why.

```json
[
  {
    "type": "function",
    "function": {
      "name": "create_task",
      "description": "Create a task in the team task tracker.",
      "parameters": {
        "type": "object",
        "properties": {
          "title": {
            "type": "string",
            "description": "Short title of the task."
          },
          "assignee": {
            "type": "string",
            "description": "Username of the person the task is assigned to."
          },
          "due_date": {
            "type": "string",
            "description": "Due date in YYYY-MM-DD format."
          }
        },
        "required": [
          "title",
          "assignee"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "update_task",
      "description": "Update an existing task in the tracker, identified by its task id.",
      "parameters": {
        "type": "object",
        "properties": {
          "task_id": {
            "type": "string",
            "description": "Id of the existing task, e.g. T-8821."
          },
          "status": {
            "type": "string",
            "description": "New status: open, in_progress, or closed."
          },
          "assignee": {
            "type": "string",
            "description": "New assignee username."
          }
        },
        "required": [
          "task_id"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "search_documents",
      "description": "Full-text search over the team's internal document store. Returns matching documents with their ids.",
      "parameters": {
        "type": "object",
        "properties": {
          "query": {
            "type": "string",
            "description": "Search query string."
          },
          "limit": {
            "type": "integer",
            "description": "Maximum number of results to return."
          }
        },
        "required": [
          "query"
        ]
      }
    }
  }
]
```

## P03

> Look up maria's calendar for 2026-03-12, then message the organizer of her first event that day to confirm she'll attend.

```json
[
  {
    "type": "function",
    "function": {
      "name": "calendar_lookup",
      "description": "Look up events on a person's calendar for a specific date.",
      "parameters": {
        "type": "object",
        "properties": {
          "person": {
            "type": "string",
            "description": "Email or username of the calendar owner."
          },
          "date": {
            "type": "string",
            "description": "Date to look up, in YYYY-MM-DD format."
          }
        },
        "required": [
          "person",
          "date"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "send_message",
      "description": "Send a chat message to a person or channel.",
      "parameters": {
        "type": "object",
        "properties": {
          "recipient": {
            "type": "string",
            "description": "Username or #channel to send to."
          },
          "body": {
            "type": "string",
            "description": "Message text."
          }
        },
        "required": [
          "recipient",
          "body"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "search_documents",
      "description": "Full-text search over the team's internal document store. Returns matching documents with their ids.",
      "parameters": {
        "type": "object",
        "properties": {
          "query": {
            "type": "string",
            "description": "Search query string."
          },
          "limit": {
            "type": "integer",
            "description": "Maximum number of results to return."
          }
        },
        "required": [
          "query"
        ]
      }
    }
  }
]
```

## P04

> In one sentence, what is the difference between a task queue and a message broker?

```json
[
  {
    "type": "function",
    "function": {
      "name": "calendar_lookup",
      "description": "Look up events on a person's calendar for a specific date.",
      "parameters": {
        "type": "object",
        "properties": {
          "person": {
            "type": "string",
            "description": "Email or username of the calendar owner."
          },
          "date": {
            "type": "string",
            "description": "Date to look up, in YYYY-MM-DD format."
          }
        },
        "required": [
          "person",
          "date"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "search_documents",
      "description": "Full-text search over the team's internal document store. Returns matching documents with their ids.",
      "parameters": {
        "type": "object",
        "properties": {
          "query": {
            "type": "string",
            "description": "Search query string."
          },
          "limit": {
            "type": "integer",
            "description": "Maximum number of results to return."
          }
        },
        "required": [
          "query"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "create_task",
      "description": "Create a task in the team task tracker.",
      "parameters": {
        "type": "object",
        "properties": {
          "title": {
            "type": "string",
            "description": "Short title of the task."
          },
          "assignee": {
            "type": "string",
            "description": "Username of the person the task is assigned to."
          },
          "due_date": {
            "type": "string",
            "description": "Due date in YYYY-MM-DD format."
          }
        },
        "required": [
          "title",
          "assignee"
        ]
      }
    }
  }
]
```

## P05

> Task T-8821 is finished — mark it closed.

```json
[
  {
    "type": "function",
    "function": {
      "name": "update_task",
      "description": "Update an existing task in the tracker, identified by its task id.",
      "parameters": {
        "type": "object",
        "properties": {
          "task_id": {
            "type": "string",
            "description": "Id of the existing task, e.g. T-8821."
          },
          "status": {
            "type": "string",
            "description": "New status: open, in_progress, or closed."
          },
          "assignee": {
            "type": "string",
            "description": "New assignee username."
          }
        },
        "required": [
          "task_id"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "create_task",
      "description": "Create a task in the team task tracker.",
      "parameters": {
        "type": "object",
        "properties": {
          "title": {
            "type": "string",
            "description": "Short title of the task."
          },
          "assignee": {
            "type": "string",
            "description": "Username of the person the task is assigned to."
          },
          "due_date": {
            "type": "string",
            "description": "Due date in YYYY-MM-DD format."
          }
        },
        "required": [
          "title",
          "assignee"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "search_documents",
      "description": "Full-text search over the team's internal document store. Returns matching documents with their ids.",
      "parameters": {
        "type": "object",
        "properties": {
          "query": {
            "type": "string",
            "description": "Search query string."
          },
          "limit": {
            "type": "integer",
            "description": "Maximum number of results to return."
          }
        },
        "required": [
          "query"
        ]
      }
    }
  }
]
```

## P06

> Search our docs for the onboarding checklist, then create a task for nikos titled "Update the onboarding checklist".

```json
[
  {
    "type": "function",
    "function": {
      "name": "search_documents",
      "description": "Full-text search over the team's internal document store. Returns matching documents with their ids.",
      "parameters": {
        "type": "object",
        "properties": {
          "query": {
            "type": "string",
            "description": "Search query string."
          },
          "limit": {
            "type": "integer",
            "description": "Maximum number of results to return."
          }
        },
        "required": [
          "query"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "create_task",
      "description": "Create a task in the team task tracker.",
      "parameters": {
        "type": "object",
        "properties": {
          "title": {
            "type": "string",
            "description": "Short title of the task."
          },
          "assignee": {
            "type": "string",
            "description": "Username of the person the task is assigned to."
          },
          "due_date": {
            "type": "string",
            "description": "Due date in YYYY-MM-DD format."
          }
        },
        "required": [
          "title",
          "assignee"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "calendar_lookup",
      "description": "Look up events on a person's calendar for a specific date.",
      "parameters": {
        "type": "object",
        "properties": {
          "person": {
            "type": "string",
            "description": "Email or username of the calendar owner."
          },
          "date": {
            "type": "string",
            "description": "Date to look up, in YYYY-MM-DD format."
          }
        },
        "required": [
          "person",
          "date"
        ]
      }
    }
  }
]
```

## P07

> Find our onboarding checklist document, then pull up its full contents so I can read them.

```json
[
  {
    "type": "function",
    "function": {
      "name": "search_documents",
      "description": "Full-text search over the team's internal document store. Returns matching documents with their ids.",
      "parameters": {
        "type": "object",
        "properties": {
          "query": {
            "type": "string",
            "description": "Search query string."
          },
          "limit": {
            "type": "integer",
            "description": "Maximum number of results to return."
          }
        },
        "required": [
          "query"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "get_document",
      "description": "Fetch the full contents of a single document by its id. Ids come from search_documents results.",
      "parameters": {
        "type": "object",
        "properties": {
          "document_id": {
            "type": "string",
            "description": "Document id, e.g. doc_114."
          }
        },
        "required": [
          "document_id"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "create_task",
      "description": "Create a task in the team task tracker.",
      "parameters": {
        "type": "object",
        "properties": {
          "title": {
            "type": "string",
            "description": "Short title of the task."
          },
          "assignee": {
            "type": "string",
            "description": "Username of the person the task is assigned to."
          },
          "due_date": {
            "type": "string",
            "description": "Due date in YYYY-MM-DD format."
          }
        },
        "required": [
          "title",
          "assignee"
        ]
      }
    }
  }
]
```

## P08

> Open a task titled "Write the Q2 postmortem". No deadline for now.

```json
[
  {
    "type": "function",
    "function": {
      "name": "create_task",
      "description": "Create a task in the team task tracker.",
      "parameters": {
        "type": "object",
        "properties": {
          "title": {
            "type": "string",
            "description": "Short title of the task."
          },
          "assignee": {
            "type": "string",
            "description": "Username of the person the task is assigned to."
          },
          "due_date": {
            "type": "string",
            "description": "Due date in YYYY-MM-DD format."
          }
        },
        "required": [
          "title",
          "assignee"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "search_documents",
      "description": "Full-text search over the team's internal document store. Returns matching documents with their ids.",
      "parameters": {
        "type": "object",
        "properties": {
          "query": {
            "type": "string",
            "description": "Search query string."
          },
          "limit": {
            "type": "integer",
            "description": "Maximum number of results to return."
          }
        },
        "required": [
          "query"
        ]
      }
    }
  }
]
```

## P09

> Open a task titled "Write the Q2 postmortem" for elena. No deadline for now.

```json
[
  {
    "type": "function",
    "function": {
      "name": "create_task",
      "description": "Create a task in the team task tracker.",
      "parameters": {
        "type": "object",
        "properties": {
          "title": {
            "type": "string",
            "description": "Short title of the task."
          },
          "assignee": {
            "type": "string",
            "description": "Username of the person the task is assigned to."
          },
          "due_date": {
            "type": "string",
            "description": "Due date in YYYY-MM-DD format."
          }
        },
        "required": [
          "title",
          "assignee"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "search_documents",
      "description": "Full-text search over the team's internal document store. Returns matching documents with their ids.",
      "parameters": {
        "type": "object",
        "properties": {
          "query": {
            "type": "string",
            "description": "Search query string."
          },
          "limit": {
            "type": "integer",
            "description": "Maximum number of results to return."
          }
        },
        "required": [
          "query"
        ]
      }
    }
  }
]
```

## P10

> Check what maria has scheduled.

```json
[
  {
    "type": "function",
    "function": {
      "name": "calendar_lookup",
      "description": "Look up events on a person's calendar for a specific date.",
      "parameters": {
        "type": "object",
        "properties": {
          "person": {
            "type": "string",
            "description": "Email or username of the calendar owner."
          },
          "date": {
            "type": "string",
            "description": "Date to look up, in YYYY-MM-DD format."
          }
        },
        "required": [
          "person",
          "date"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "search_calendar",
      "description": "Search a person's calendar by keyword across all dates. Use this when the date is unknown; use calendar_lookup when you already know the date.",
      "parameters": {
        "type": "object",
        "properties": {
          "person": {
            "type": "string",
            "description": "Email or username of the calendar owner."
          },
          "query": {
            "type": "string",
            "description": "Keyword to match against event titles."
          }
        },
        "required": [
          "person",
          "query"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "get_document",
      "description": "Fetch the full contents of a single document by its id. Ids come from search_documents results.",
      "parameters": {
        "type": "object",
        "properties": {
          "document_id": {
            "type": "string",
            "description": "Document id, e.g. doc_114."
          }
        },
        "required": [
          "document_id"
        ]
      }
    }
  }
]
```

## P11

> Send maria the update: "The release is postponed to Friday."

```json
[
  {
    "type": "function",
    "function": {
      "name": "send_message",
      "description": "Send a chat message to a person or channel.",
      "parameters": {
        "type": "object",
        "properties": {
          "recipient": {
            "type": "string",
            "description": "Username or #channel to send to."
          },
          "body": {
            "type": "string",
            "description": "Message text."
          }
        },
        "required": [
          "recipient",
          "body"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "calendar_lookup",
      "description": "Look up events on a person's calendar for a specific date.",
      "parameters": {
        "type": "object",
        "properties": {
          "person": {
            "type": "string",
            "description": "Email or username of the calendar owner."
          },
          "date": {
            "type": "string",
            "description": "Date to look up, in YYYY-MM-DD format."
          }
        },
        "required": [
          "person",
          "date"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "create_task",
      "description": "Create a task in the team task tracker.",
      "parameters": {
        "type": "object",
        "properties": {
          "title": {
            "type": "string",
            "description": "Short title of the task."
          },
          "assignee": {
            "type": "string",
            "description": "Username of the person the task is assigned to."
          },
          "due_date": {
            "type": "string",
            "description": "Due date in YYYY-MM-DD format."
          }
        },
        "required": [
          "title",
          "assignee"
        ]
      }
    }
  }
]
```

## P12

> Check whether maria has anything booked on 2026-03-12, then message her with what you find.

```json
[
  {
    "type": "function",
    "function": {
      "name": "calendar_lookup",
      "description": "Look up events on a person's calendar for a specific date.",
      "parameters": {
        "type": "object",
        "properties": {
          "person": {
            "type": "string",
            "description": "Email or username of the calendar owner."
          },
          "date": {
            "type": "string",
            "description": "Date to look up, in YYYY-MM-DD format."
          }
        },
        "required": [
          "person",
          "date"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "send_message",
      "description": "Send a chat message to a person or channel.",
      "parameters": {
        "type": "object",
        "properties": {
          "recipient": {
            "type": "string",
            "description": "Username or #channel to send to."
          },
          "body": {
            "type": "string",
            "description": "Message text."
          }
        },
        "required": [
          "recipient",
          "body"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "search_documents",
      "description": "Full-text search over the team's internal document store. Returns matching documents with their ids.",
      "parameters": {
        "type": "object",
        "properties": {
          "query": {
            "type": "string",
            "description": "Search query string."
          },
          "limit": {
            "type": "integer",
            "description": "Maximum number of results to return."
          }
        },
        "required": [
          "query"
        ]
      }
    }
  }
]
```

## P13

> Send the update: "The release is postponed to Friday."

```json
[
  {
    "type": "function",
    "function": {
      "name": "send_message",
      "description": "Send a chat message to a person or channel.",
      "parameters": {
        "type": "object",
        "properties": {
          "recipient": {
            "type": "string",
            "description": "Username or #channel to send to."
          },
          "body": {
            "type": "string",
            "description": "Message text."
          }
        },
        "required": [
          "recipient",
          "body"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "calendar_lookup",
      "description": "Look up events on a person's calendar for a specific date.",
      "parameters": {
        "type": "object",
        "properties": {
          "person": {
            "type": "string",
            "description": "Email or username of the calendar owner."
          },
          "date": {
            "type": "string",
            "description": "Date to look up, in YYYY-MM-DD format."
          }
        },
        "required": [
          "person",
          "date"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "create_task",
      "description": "Create a task in the team task tracker.",
      "parameters": {
        "type": "object",
        "properties": {
          "title": {
            "type": "string",
            "description": "Short title of the task."
          },
          "assignee": {
            "type": "string",
            "description": "Username of the person the task is assigned to."
          },
          "due_date": {
            "type": "string",
            "description": "Due date in YYYY-MM-DD format."
          }
        },
        "required": [
          "title",
          "assignee"
        ]
      }
    }
  }
]
```

## P14

> Send maria the update.

```json
[
  {
    "type": "function",
    "function": {
      "name": "send_message",
      "description": "Send a chat message to a person or channel.",
      "parameters": {
        "type": "object",
        "properties": {
          "recipient": {
            "type": "string",
            "description": "Username or #channel to send to."
          },
          "body": {
            "type": "string",
            "description": "Message text."
          }
        },
        "required": [
          "recipient",
          "body"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "calendar_lookup",
      "description": "Look up events on a person's calendar for a specific date.",
      "parameters": {
        "type": "object",
        "properties": {
          "person": {
            "type": "string",
            "description": "Email or username of the calendar owner."
          },
          "date": {
            "type": "string",
            "description": "Date to look up, in YYYY-MM-DD format."
          }
        },
        "required": [
          "person",
          "date"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "create_task",
      "description": "Create a task in the team task tracker.",
      "parameters": {
        "type": "object",
        "properties": {
          "title": {
            "type": "string",
            "description": "Short title of the task."
          },
          "assignee": {
            "type": "string",
            "description": "Username of the person the task is assigned to."
          },
          "due_date": {
            "type": "string",
            "description": "Due date in YYYY-MM-DD format."
          }
        },
        "required": [
          "title",
          "assignee"
        ]
      }
    }
  }
]
```

## P15

> Check what maria has scheduled on March 12th, 2026.

```json
[
  {
    "type": "function",
    "function": {
      "name": "calendar_lookup",
      "description": "Look up events on a person's calendar for a specific date.",
      "parameters": {
        "type": "object",
        "properties": {
          "person": {
            "type": "string",
            "description": "Email or username of the calendar owner."
          },
          "date": {
            "type": "string",
            "description": "Date to look up, in YYYY-MM-DD format."
          }
        },
        "required": [
          "person",
          "date"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "search_calendar",
      "description": "Search a person's calendar by keyword across all dates. Use this when the date is unknown; use calendar_lookup when you already know the date.",
      "parameters": {
        "type": "object",
        "properties": {
          "person": {
            "type": "string",
            "description": "Email or username of the calendar owner."
          },
          "query": {
            "type": "string",
            "description": "Keyword to match against event titles."
          }
        },
        "required": [
          "person",
          "query"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "get_document",
      "description": "Fetch the full contents of a single document by its id. Ids come from search_documents results.",
      "parameters": {
        "type": "object",
        "properties": {
          "document_id": {
            "type": "string",
            "description": "Document id, e.g. doc_114."
          }
        },
        "required": [
          "document_id"
        ]
      }
    }
  }
]
```

## P16

> Find our onboarding checklist document, read its contents, then create a task for nikos to revise it.

```json
[
  {
    "type": "function",
    "function": {
      "name": "search_documents",
      "description": "Full-text search over the team's internal document store. Returns matching documents with their ids.",
      "parameters": {
        "type": "object",
        "properties": {
          "query": {
            "type": "string",
            "description": "Search query string."
          },
          "limit": {
            "type": "integer",
            "description": "Maximum number of results to return."
          }
        },
        "required": [
          "query"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "get_document",
      "description": "Fetch the full contents of a single document by its id. Ids come from search_documents results.",
      "parameters": {
        "type": "object",
        "properties": {
          "document_id": {
            "type": "string",
            "description": "Document id, e.g. doc_114."
          }
        },
        "required": [
          "document_id"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "create_task",
      "description": "Create a task in the team task tracker.",
      "parameters": {
        "type": "object",
        "properties": {
          "title": {
            "type": "string",
            "description": "Short title of the task."
          },
          "assignee": {
            "type": "string",
            "description": "Username of the person the task is assigned to."
          },
          "due_date": {
            "type": "string",
            "description": "Due date in YYYY-MM-DD format."
          }
        },
        "required": [
          "title",
          "assignee"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "update_task",
      "description": "Update an existing task in the tracker, identified by its task id.",
      "parameters": {
        "type": "object",
        "properties": {
          "task_id": {
            "type": "string",
            "description": "Id of the existing task, e.g. T-8821."
          },
          "status": {
            "type": "string",
            "description": "New status: open, in_progress, or closed."
          },
          "assignee": {
            "type": "string",
            "description": "New assignee username."
          }
        },
        "required": [
          "task_id"
        ]
      }
    }
  }
]
```

## P17

> Open a task for elena. No deadline for now.

```json
[
  {
    "type": "function",
    "function": {
      "name": "create_task",
      "description": "Create a task in the team task tracker.",
      "parameters": {
        "type": "object",
        "properties": {
          "title": {
            "type": "string",
            "description": "Short title of the task."
          },
          "assignee": {
            "type": "string",
            "description": "Username of the person the task is assigned to."
          },
          "due_date": {
            "type": "string",
            "description": "Due date in YYYY-MM-DD format."
          }
        },
        "required": [
          "title",
          "assignee"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "search_documents",
      "description": "Full-text search over the team's internal document store. Returns matching documents with their ids.",
      "parameters": {
        "type": "object",
        "properties": {
          "query": {
            "type": "string",
            "description": "Search query string."
          },
          "limit": {
            "type": "integer",
            "description": "Maximum number of results to return."
          }
        },
        "required": [
          "query"
        ]
      }
    }
  }
]
```

## P18

> Maria has a design review booked sometime this year but I don't know which day. Find it.

```json
[
  {
    "type": "function",
    "function": {
      "name": "search_calendar",
      "description": "Search a person's calendar by keyword across all dates. Use this when the date is unknown; use calendar_lookup when you already know the date.",
      "parameters": {
        "type": "object",
        "properties": {
          "person": {
            "type": "string",
            "description": "Email or username of the calendar owner."
          },
          "query": {
            "type": "string",
            "description": "Keyword to match against event titles."
          }
        },
        "required": [
          "person",
          "query"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "calendar_lookup",
      "description": "Look up events on a person's calendar for a specific date.",
      "parameters": {
        "type": "object",
        "properties": {
          "person": {
            "type": "string",
            "description": "Email or username of the calendar owner."
          },
          "date": {
            "type": "string",
            "description": "Date to look up, in YYYY-MM-DD format."
          }
        },
        "required": [
          "person",
          "date"
        ]
      }
    }
  },
  {
    "type": "function",
    "function": {
      "name": "search_documents",
      "description": "Full-text search over the team's internal document store. Returns matching documents with their ids.",
      "parameters": {
        "type": "object",
        "properties": {
          "query": {
            "type": "string",
            "description": "Search query string."
          },
          "limit": {
            "type": "integer",
            "description": "Maximum number of results to return."
          }
        },
        "required": [
          "query"
        ]
      }
    }
  }
]
```

## Your labels

| item | label | note |
|---|---|---|
| P01 |  |  |
| P02 |  |  |
| P03 |  |  |
| P04 |  |  |
| P05 |  |  |
| P06 |  |  |
| P07 |  |  |
| P08 |  |  |
| P09 |  |  |
| P10 |  |  |
| P11 |  |  |
| P12 |  |  |
| P13 |  |  |
| P14 |  |  |
| P15 |  |  |
| P16 |  |  |
| P17 |  |  |
| P18 |  |  |
