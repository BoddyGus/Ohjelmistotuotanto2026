*** Settings ***
Resource  resource.robot
Library  OperatingSystem
Suite Setup  Open And Configure Browser
Suite Teardown  Close Browser
Test Setup  Reset References

*** Test Cases ***
User can download BibTex file
    Go To  ${HOME_URL}/new_reference
    Fill Text  [name="citation_key"]  download-test
    Select Options By  [name="type"]  value  book
    Fill Text  [name="author"]  Test Author
    Fill Text  [name="title"]  Test Book
    Fill Text  [name="year"]  2026
    Fill Text  [name="publication"]  Test Publisher
    Click  button >> text=Add reference

    Go To  ${HOME_URL}
    ${download_promise}=  Promise To Wait For Download  saveAs=${OUTPUT DIR}${/}references.bib
    Click  text=Download selected BibTeX
    Wait For  ${download_promise}

    File Should Exist  ${OUTPUT DIR}${/}references.bib
    ${bib}=  Get File  ${OUTPUT DIR}${/}references.bib
    Should Contain  ${bib}  @book{download-test,
    Should Contain  ${bib}  author = {Test Author}
    Should Contain  ${bib}  title = {Test Book}
    Should Contain  ${bib}  publisher = {Test Publisher}


Deleted reference is not included in BibTeX export
    Add Test Reference  export-keep  Kept Book
    Add Test Reference  export-gone  Deleted Book

    Go To  ${HOME_URL}
    Click  li:has-text("export-gone") >> a[href$="/delete"]
    Click  button >> text=Confirm delete
    Get Text  body  *=  Reference deleted successfully.

    ${download_promise}=  Promise To Wait For Download  saveAs=${OUTPUT DIR}${/}references-after-delete.bib
    Click  text=Download selected BibTeX
    Wait For  ${download_promise}

    ${bib}=  Get File  ${OUTPUT DIR}${/}references-after-delete.bib
    Should Contain  ${bib}  @book{export-keep,
    Should Not Contain  ${bib}  export-gone
    Should Not Contain  ${bib}  Deleted Book


Selecting references updates the BibTeX preview and download
    Add Test Reference  preview-keep  Preview Kept Book
    Add Test Reference  preview-skip  Preview Skipped Book

    Go To  ${HOME_URL}
    Get Text  id=selection-count  ==  2 of 2 selected
    Get Text  id=bibtex-preview  *=  @book{preview-keep,
    Get Text  id=bibtex-preview  *=  @book{preview-skip,

    Uncheck Checkbox  css=input[aria-label="Include preview-skip: Preview Skipped Book (2026) in BibTeX export"]
    Get Text  id=selection-count  ==  1 of 2 selected
    Wait For Elements State  css=pre#bibtex-preview[aria-busy="false"]  visible  timeout=5s
    ${preview}=  Get Text  id=bibtex-preview
    Should Contain  ${preview}  @book{preview-keep,
    Should Not Contain  ${preview}  preview-skip

    ${download_promise}=  Promise To Wait For Download  saveAs=${OUTPUT DIR}${/}references-selected.bib
    Click  text=Download selected BibTeX
    Wait For  ${download_promise}
    ${bib}=  Get File  ${OUTPUT DIR}${/}references-selected.bib
    Should Contain  ${bib}  @book{preview-keep,
    Should Not Contain  ${bib}  preview-skip


Keyboard users can select references and use bulk actions
    Add Test Reference  keyboard-one  Keyboard First Book
    Add Test Reference  keyboard-two  Keyboard Second Book

    Go To  ${HOME_URL}
    Focus  css=input[aria-label="Include keyboard-one: Keyboard First Book (2026) in BibTeX export"]
    Press Keys  css=input[aria-label="Include keyboard-one: Keyboard First Book (2026) in BibTeX export"]  Space
    Get Text  id=selection-count  ==  1 of 2 selected

    Focus  id=clear-all-references
    Press Keys  id=clear-all-references  Enter
    Get Text  id=selection-count  ==  0 of 2 selected

    Focus  id=select-all-references
    Press Keys  id=select-all-references  Enter
    Get Text  id=selection-count  ==  2 of 2 selected
    Wait For Elements State  css=pre#bibtex-preview[aria-busy="false"]  visible  timeout=5s


User can select and clear all references
    Add Test Reference  select-all-one  First Book
    Add Test Reference  select-all-two  Second Book

    Go To  ${HOME_URL}
    Click  id=clear-all-references
    Get Text  id=selection-count  ==  0 of 2 selected
    Get Text  id=bibtex-preview-empty  *=  No references are selected.
    Click  text=Download selected BibTeX
    Get Text  id=bibtex-preview-empty  *=  Select at least one reference before downloading.

    Click  id=select-all-references
    Get Text  id=selection-count  ==  2 of 2 selected
    Get Text  id=bibtex-preview  *=  @book{select-all-one,
    Get Text  id=bibtex-preview  *=  @book{select-all-two,


Reference list pagination keeps selection and preview across pages
    FOR  ${index}  IN RANGE  1  8
        Add Test Reference  page-${index}  Page Book ${index}
    END

    Go To  ${HOME_URL}
    Get Text  id=selection-count  ==  7 of 7 selected
    Get Text  id=reference-page-status  ==  Page 1 of 2
    Click  id=next-reference-page
    Get Text  id=reference-page-status  ==  Page 2 of 2
    Uncheck Checkbox  css=input[aria-label="Include page-6: Page Book 6 (2026) in BibTeX export"]
    Get Text  id=selection-count  ==  6 of 7 selected
    Wait For Elements State  css=pre#bibtex-preview[aria-busy="false"]  visible  timeout=5s

    ${preview}=  Get Text  id=bibtex-preview
    Should Not Contain  ${preview}  page-6
    Should Contain  ${preview}  page-1
    Should Contain  ${preview}  page-7

    ${download_promise}=  Promise To Wait For Download  saveAs=${OUTPUT DIR}${/}references-paged-selection.bib
    Click  text=Download selected BibTeX
    Wait For  ${download_promise}
    ${bib}=  Get File  ${OUTPUT DIR}${/}references-paged-selection.bib
    Should Contain  ${bib}  @book{page-1,
    Should Contain  ${bib}  @book{page-7,
    Should Not Contain  ${bib}  page-6

    Click  id=previous-reference-page
    Get Text  id=reference-page-status  ==  Page 1 of 2
    Get Checkbox State  css=input[aria-label="Include page-1: Page Book 1 (2026) in BibTeX export"]  ==  checked
    Get Checkbox State  css=input[aria-label="Include page-6: Page Book 6 (2026) in BibTeX export"]  ==  unchecked
