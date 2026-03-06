All the following information can also be found on our main wiki page: https://scientia.decesare.dev:8000

# For Users
The api is deployed to http://cloud-vm-42-246.doc.ic.ac.uk.
This can only be accessed from **within the DoC network**. 

If you are trying to access the API from outside DoC, use the mirror provided at https://scientia.decesare.dev:8000/docs.
However, be warned that this version might not always be perfectly up to date.

For both of these options, the interactive docs page can be found at `/docs`

Alternatively, build and deploy the docker image yourself:

To build a local version and run:
> ```bash
> docker build -t optimise:latest .
> docker run -d -p 8000:80 optimise:latest
> ```

To run a prebuilt image: 
> ```bash
> docker run -d -p 8000:80 xiphiasxiphian/optimise-my-cw:latest
> ```

The service can now be found at `localhost:8000`, with the docs at `localhost:8000/docs`

# For Developers
## Dependencies
To run this service, you will require to install `uv` from https://docs.astral.sh/uv/getting-started/installation/

## Running the API
To run the api locally, use
> ```bash
> uv run fastapi dev ./src/main.py
> ```
Or alternatively, you can run it using docker using the steps above

## Testing
A test suite is provided in the `tests/` folder. These can be run using
> ```bash
> uv run pytest
> ```

A linter is also provided, and can be run with
> ```bash
> uv run ruff check src/
> ```

## Code Style
### Python
Please adhere to the Python [PEP8 Style Guide](https://peps.python.org/pep-0008/).
In particular:
- Use type annotations for *all* functions
- Write
  [docstrings](https://google.github.io/styleguide/pyguide.html#381-docstrings)
  for *all* modules and *most* functions, using
  [Google-Style docstrings](https://google.github.io/styleguide/pyguide.html#383-functions-and-methods)
  for functions and methods.
  <details>
  <summary>Example of Google-Style docstring</summary>

  ```python
    def fetch_smalltable_rows(
    table_handle: smalltable.Table,
    keys: Sequence[bytes | str],
    require_all_keys: bool = False,
    ) -> Mapping[bytes, tuple[str, ...]]:
        """Fetches rows from a Smalltable.
    
        Retrieves rows pertaining to the given keys from the Table instance
        represented by table_handle.  String keys will be UTF-8 encoded.
    
        Args:
            table_handle: An open smalltable.Table instance.
            keys: A sequence of strings representing the key of each table
            row to fetch.  String keys will be UTF-8 encoded.
            require_all_keys: If True only rows with values set for all keys will be
            returned.
    
        Returns:
            A dict mapping keys to the corresponding table row data
            fetched. Each row is represented as a tuple of strings. For
            example:
    
            {b'Serak': ('Rigel VII', 'Preparer'),
            b'Zim': ('Irk', 'Invader'),
            b'Lrrr': ('Omicron Persei 8', 'Emperor')}
    
            Returned keys are always bytes.  If a key from the keys argument is
            missing from the dictionary, then that row was not found in the
            table (and require_all_keys must have been False).
    
        Raises:
            IOError: An error occurred accessing the smalltable.
        """
  ```
  </details>
