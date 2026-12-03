*** Settings ***
Resource    resource.robot
Test Setup    Open And Configure Browser
Test Teardown    Close Browser


*** Test Cases ***

Publication URL Field Is Available
    Go To    ${HOME_URL}/new_reference

    Get Text    body    *=    Publication URL:

    Get Text    body    *=    Fetch metadata


Empty Publication URL Shows An Error
    Go To    ${HOME_URL}/new_reference

    Click    [id="fetch-metadata-button"]

    Wait For Elements State    [id="metadata-status"].metadata-status--error    visible    timeout=5s

    Get Text    [id="metadata-status"]    *=    Please enter a publication URL.


Unsupported URL Protocol Shows An Error
    Go To    ${HOME_URL}/new_reference

    Fill Text    [id="publication_url"]    ftp://publisher.example/article

    Click    [id="fetch-metadata-button"]

    Wait For Elements State    [id="metadata-status"].metadata-status--error    visible    timeout=5s

    Get Text    [id="metadata-status"]    *=    Only HTTP and HTTPS publication URLs are supported.


Metadata Lookup Does Not Submit The Reference Form
    Go To    ${HOME_URL}/new_reference

    Fill Text    [id="publication_url"]    ftp://publisher.example/article

    Click    [id="fetch-metadata-button"]

    Wait For Elements State    [id="metadata-status"].metadata-status--error    visible    timeout=5s

    Get Text    body    *=    Citation key:

    Get Text    body    *=    Author: