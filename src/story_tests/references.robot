*** Settings ***
Resource  resource.robot
Suite Setup  Open And Configure Browser
Suite Teardown  Close Browser
Test Setup  Reset References

*** Test Cases ***
Homepage shows reference application
    Go To  ${HOME_URL}
    Get Title  ==  Pooki - References
    Get Text  body  *=  No references have been added.

User can open add reference page
    Go To  ${HOME_URL}
    Click  text=Add a new reference
    Get Text  body  *=  Add a new reference
    Get Element States  [name="citation_key"]  contains  visible
    Get Element States  [name="author"]  contains  visible
    Get Element States  [name="title"]  contains  visible

User can cancel adding a reference
    Go To  ${HOME_URL}
    Click  text=Add a new reference
    Fill Text  [name="citation_key"]  cancel-test
    Select Options By  [name="type"]  value  book
    Fill Text  [name="author"]  Test Author
    Fill Text  [name="title"]  Test Title
    Fill Text  [name="year"]  2026
    Click  text=Cancel
    Get Title  ==  Pooki - References
    Get Text  body  *=  No references have been added.
    Get Text  body  not contains  cancel-test


User can open reference details from the list
    Go To  ${HOME_URL}/new_reference
    Fill Text  [name="citation_key"]  detail1
    Select Options By  [name="type"]  value  book
    Fill Text  [name="author"]  Ada Lovelace
    Fill Text  [name="title"]  Notes
    Fill Text  [name="year"]  1843
    Fill Text  [name="publication"]  Publisher
    Click  button >> text=Add reference
    Get Text  body  *=  Reference added successfully.
    Click  css=.reference-link
    Get Text  h1  ==  Reference details
    Get Text  body  *=  detail1
    Get Text  body  *=  book
    Get Text  body  *=  Ada Lovelace
    Get Text  body  *=  Notes
    Get Text  body  *=  1843
    Get Text  body  *=  Publisher

User can return from reference details to the list
    Go To  ${HOME_URL}/new_reference
    Fill Text  [name="citation_key"]  detail2
    Select Options By  [name="type"]  value  book
    Fill Text  [name="author"]  Grace Hopper
    Fill Text  [name="title"]  Compilers
    Fill Text  [name="year"]  1952
    Click  button >> text=Add reference
    Click  css=.reference-link
    Click  text=Back to reference list
    Get Title  ==  Pooki - References
    Get Text  body  *=  detail2

User can edit an existing reference including its citation key
    Go To  ${HOME_URL}/new_reference
    Fill Text  [name="citation_key"]  before-edit
    Select Options By  [name="type"]  value  book
    Fill Text  [name="author"]  Original Author
    Fill Text  [name="title"]  Original Title
    Fill Text  [name="year"]  2020
    Fill Text  [name="publication"]  Original Publisher
    Click  button >> text=Add reference
    Click  css=.reference-link
    Click  text=Edit reference
    Get Text  h1  ==  Edit reference
    Get Property  [name="citation_key"]  value  ==  before-edit
    Fill Text  [name="citation_key"]  after-edit
    Fill Text  [name="title"]  Updated Title
    Click  button >> text=Save changes
    Get Text  body  *=  after-edit
    Get Text  body  *=  Updated Title
    Get Text  body  *=  Reference updated successfully.

Unknown reference shows not found message
    Go To  ${HOME_URL}/references/999999
    Get Text  body  *=  Reference not found
    Click  text=Back to reference list
    Get Title  ==  Pooki - References

User is asked to confirm before deleting a reference
    Add Test Reference  del1  Delete Me
    Go To  ${HOME_URL}
    Click  a[href$="/delete"]
    Get Text  h1  ==  Delete Reference
    Get Text  body  *=  Are you sure you want to delete
    Get Text  body  *=  Delete Me
    Get Text  body  *=  Test Author

User can cancel deleting a reference
    Add Test Reference  del2  Keep Me
    Go To  ${HOME_URL}
    Click  a[href$="/delete"]
    Click  text=Cancel
    Get Title  ==  Pooki - References
    Get Text  body  *=  del2

User can delete a reference after confirming
    Add Test Reference  del3  Remove Me
    Go To  ${HOME_URL}
    Click  a[href$="/delete"]
    Click  button >> text=Confirm delete
    Get Text  body  *=  Reference deleted successfully.
    Get Text  body  *=  No references have been added.
    Get Text  body  not contains  del3

Deleting unknown reference shows not found message
    Go To  ${HOME_URL}/references/999999/delete
    Get Text  body  *=  Reference not found

User can search references and clear the search
    Add Test Reference  search-title  Alpha Search Title
    Add Test Reference  search-author  Different Title  Grace Hopper
    Add Test Reference  search-publication  Another Title  Test Author  Journal of Testing
    Go To  ${HOME_URL}/?search=ALPHA+SEARCH
    Get Text  body  *=  search-title
    Get Property  [name="search"]  value  ==  ALPHA SEARCH
    Get Text  body  not contains  search-author
    Go To  ${HOME_URL}/?search=SEARCH-TITLE
    Get Text  body  *=  search-title
    Get Text  body  not contains  search-author
    Click  text=Clear search and filters
    Get Text  body  *=  search-title
    Get Text  body  *=  search-author
    Get Text  body  *=  search-publication

User can search references by author and publication
    Add Test Reference  search-author  Author Search Title  Grace Hopper
    Add Test Reference  search-publication  Publication Search Title  Test Author  Journal of Testing
    Go To  ${HOME_URL}/?search=grace+hopper
    Get Text  body  *=  search-author
    Get Text  body  not contains  search-publication
    Go To  ${HOME_URL}/?search=JOURNAL+OF+TESTING
    Get Text  body  *=  search-publication
    Get Text  body  not contains  search-author

References are listed alphabetically by title regardless of capitalization
    Add Test Reference  sort-zebra  zebra title
    Add Test Reference  sort-alpha  Alpha title
    Add Test Reference  sort-middle  middle title
    Go To  ${HOME_URL}
    Get Text  .reference-item >> nth=0  *=  Alpha title
    Get Text  .reference-item >> nth=1  *=  middle title
    Get Text  .reference-item >> nth=2  *=  zebra title

No-match search shows an informative message
    Add Test Reference  search-only  Existing Title
    Go To  ${HOME_URL}/?search=not-found
    Get Text  body  *=  No references match your search or filters.

User can add multiple new tags to a reference
    Go To  ${HOME_URL}/new_reference
    Fill Text  [name="citation_key"]  multiple-tags
    Select Options By  [name="type"]  value  book
    Fill Text  [name="author"]  Test Author
    Fill Text  [name="title"]  Tagged Reference
    Fill Text  [name="year"]  2026
    Fill Text  [name="new_tag"]  Literature, Research
    Click  button >> text=Add reference
    Get Text  body  *=  Reference added successfully.
    Click  css=.reference-link
    Get Text  body  *=  Literature, Research
