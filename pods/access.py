from __future__ import print_function
from __future__ import absolute_import, division
import sys
import os

import json
import yaml

import logging

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)s %(message)s",
    filename="/tmp/sods.log",
    filemode="w",
)

from .config import *

DATAPATH = os.path.expanduser(os.path.expandvars(config.get("datasets", "dir")))
overide_manual_authorize = False

# Read data resources from json file.
# Don't do this when ReadTheDocs is scanning as it breaks things
on_rtd = os.environ.get("READTHEDOCS", None) == "True"  # Checks if RTD is scanning

if not (on_rtd):
    path = os.path.join(os.path.dirname(__file__), "data_resources.json")
    from io import open as iopen

    json_data = iopen(path, encoding="utf-8").read()
    data_resources = json.loads(json_data)

if not (on_rtd):
    path = os.path.join(os.path.dirname(__file__), "football_teams.json")
    from io import open as iopen

    json_data = iopen(path, encoding="utf-8").read()
    football_dict = json.loads(json_data)


    
def prompt_stdin(prompt):
    """Ask user for agreeing to data set licenses."""
    # raw_input returns the empty string for "enter"
    yes = set(["yes", "y"])
    no = set(["no", "n"])

    try:
        print(prompt)
        if sys.version_info >= (3, 0):
            choice = input().lower()
        else:
            choice = raw_input().lower()
        # would like to test for which exceptions here
    except:
        print("Stdin is not implemented.")
        print("You need to set")
        print("overide_manual_authorize=True")
        print("to proceed with the download. Please set that variable and continue.")
        raise 

    if choice in yes:
        return True
    elif choice in no:
        return False
    else:
        print("Your response was a " + choice)
        print("Please respond with 'yes', 'y' or 'no', 'n'")

#: Seconds to wait on a connection before giving up. A host that has gone away
#: otherwise stalls until the operating system gives up, which can take minutes.
DEFAULT_DOWNLOAD_TIMEOUT = 60


def download_url(
        url,
        dir_name=".",
        save_name=None,
        store_directory=None,
        messages=True,
        suffix="",
        timeout=DEFAULT_DOWNLOAD_TIMEOUT,
):
    """Download a file from a url and save it to disk.

    :param timeout: seconds to wait for the connection, and for each read,
        before raising a ValueError (or an OSError for a stalled read).
    """
    import socket

    if sys.version_info >= (3, 0):
        from urllib.parse import quote
        from urllib.request import urlopen
        from urllib.error import HTTPError, URLError
    else:
        from urllib2 import quote
        from urllib2 import urlopen
        from urllib2 import URLError as HTTPError
    i = url.rfind("/")
    file = url[i + 1 :]
    if store_directory is not None:
        dir_name = os.path.join(dir_name, store_directory)
    if save_name is None:
        save_name = file
    save_name = os.path.join(dir_name, save_name)
    print("Downloading ", url, "->", save_name)
    if not os.path.exists(dir_name):
        os.makedirs(dir_name)
    try:
        response = urlopen(url + suffix, timeout=timeout)
    except socket.timeout:
        raise ValueError(
            "Tried url "
            + url
            + suffix
            + " and received no response within "
            + str(timeout)
            + " seconds"
        )
    except HTTPError as e:
        if not hasattr(e, "code"):
            raise
        if e.code > 399 and e.code < 500:
            raise ValueError(
                "Tried url "
                + url
                + suffix
                + " and received client error "
                + str(e.code)
            )
        elif e.code > 499:
            raise ValueError(
                "Tried url "
                + url
                + suffix
                + " and received server error "
                + str(e.code)
            )
    except URLError as e:
        raise ValueError(
            "Tried url " + url + suffix + " and failed with error " + str(e.reason)
        )
    with open(save_name, "wb") as f:
        meta = response.info()
        content_length_str = meta.get("Content-Length")
        if content_length_str:
            # if sys.version_info>=(3,0):
            try:
                file_size = int(content_length_str)
            except:
                try:
                    file_size = int(content_length_str[0])
                except:
                    file_size = None
            if file_size == 1:
                file_size = None
            # else:
            #    file_size = int(content_length_str)
        else:
            file_size = None

        status = ""
        file_size_dl = 0
        block_sz = 8192
        line_length = 30
        percentage = 1.0 / line_length

        if file_size:
            print(
                "|"
                + "{:^{ll}}".format(
                    "Downloading {:7.3f}MB".format(file_size / (1048576.0)),
                    ll=line_length,
                )
                + "|"
            )
            from itertools import cycle

            cycle_str = cycle(">")
            sys.stdout.write("|")

        while True:
            buff = response.read(block_sz)
            if not buff:
                break
            file_size_dl += len(buff)
            f.write(buff)

            # If content_length_str was incorrect, we can end up with many too many equals signs, catches this edge case
            # correct_meta = float(file_size_dl)/file_size <= 1.0

            if file_size:
                if (float(file_size_dl) / file_size) >= percentage:
                    sys.stdout.write(next(cycle_str))
                    sys.stdout.flush()
                    percentage += 1.0 / line_length
                # percentage = "="*int(line_length*float(file_size_dl)/file_size)
                # status = r"[{perc: <{ll}}] {dl:7.3f}/{full:.3f}MB".format(dl=file_size_dl/(1048576.), full=file_size/(1048576.), ll=line_length, perc=percentage)
            else:
                sys.stdout.write(" " * (len(status)) + "\r")
                status = r"{dl:7.3f}MB".format(
                    dl=file_size_dl / (1048576.0),
                    ll=line_length,
                    perc="."
                    * int(line_length * float(file_size_dl / (10 * 1048576.0))),
                )
                sys.stdout.write(status)
                sys.stdout.flush()

            # sys.stdout.write(status)

        if file_size:
            sys.stdout.write("|")
            sys.stdout.flush()

        print(status)
        # if we wanted to get more sophisticated maybe we should check the response code here again even for successes.

def data_details_return(data, data_set):
    """Update the data details component of the data dictionary with details drawn from the data_resources.json file."""
    data.update(data_resources[data_set])
    return data



def mirror_urls(url, mirrors):
    """List the mirror URLs for a primary url.

    :param url: the primary URL of a file.
    :param mirrors: a dictionary mapping a primary URL prefix to a list of
        mirror prefixes, as in the ``mirrors`` field of a data resource.
    :returns: for each primary prefix that ``url`` starts with, the url with
        that prefix replaced by each mirror prefix, in order.
    """
    found = []
    for prefix, replacements in (mirrors or {}).items():
        if url.startswith(prefix):
            found.extend(replacement + url[len(prefix):] for replacement in replacements)
    return found


#: Primary URL prefixes that have failed in this session and then been
#: served by a mirror. Later files under these prefixes try the mirror first,
#: so a primary host that hangs costs one timeout rather than one per file.
_demoted_prefixes = set()


def _download_with_mirrors(dr, url, **kwargs):
    """Download one file, trying the mirrors listed in ``dr`` if the primary fails.

    The primary url is tried first. If it fails (a ``ValueError`` for HTTP and
    connection errors and timeouts, or an ``OSError`` for a read that stalls
    part way) each mirror is tried in turn, with any partial file removed
    first. If a mirror succeeds, the primary's prefix is remembered and later
    files try the mirror first, keeping the primary as the last resort. If
    every source fails, the primary's error is raised, because that is the one
    the user needs to know about.
    """
    mirrors = dr.get("mirrors")
    alternatives = mirror_urls(url, mirrors)
    if not alternatives:
        return download_url(url=url, **kwargs)

    prefixes = [prefix for prefix in mirrors if url.startswith(prefix)]
    if any(prefix in _demoted_prefixes for prefix in prefixes):
        candidates = alternatives + [url]
    else:
        candidates = [url] + alternatives

    save_path = os.path.join(
        kwargs.get("dir_name", "."),
        kwargs.get("store_directory") or "",
        kwargs.get("save_name") or url[url.rfind("/") + 1:],
    )
    existed = os.path.exists(save_path)
    primary_error = None
    for candidate in candidates:
        try:
            result = download_url(url=candidate, **kwargs)
        except (ValueError, OSError) as error:
            if candidate == url:
                primary_error = error
            print("Download failed (" + str(error) + ").")
            if not existed and os.path.exists(save_path):
                os.unlink(save_path)
            continue
        if candidate != url:
            _demoted_prefixes.update(prefixes)
        return result
    raise primary_error


def download_data(dataset_name=None, prompt=prompt_stdin):
    """Check with the user that the are happy with terms and conditions for the data set, then download it.

    If the data resource has a ``mirrors`` field mapping a URL prefix to mirror
    prefixes, a file that cannot be fetched from its primary URL is fetched
    from the mirrors instead.
    """

    dr = data_resources[dataset_name]
    if not authorize_download(dataset_name, prompt=prompt):
        raise Exception("Permission to download data set denied.")

    if "suffices" in dr:
        for url, filenames, suffices in zip(dr["urls"], dr["files"], dr["suffices"]):
            for filename, suffix in zip(filenames, suffices):
                _download_with_mirrors(
                    dr,
                    url=os.path.join(url, filename).replace(" ", "%20"),
                    dir_name = DATAPATH,
                    save_name = filename,
                    store_directory=dataset_name,
                    suffix=suffix,
                )
    elif "dirs" in dr:
        for url, dirnames, filenames in zip(dr["urls"], dr["dirs"], dr["files"]):
            for filename, dirname in zip(filenames, dirnames):
                print(filename, dirname)
                _download_with_mirrors(
                    dr,
                    url=os.path.join(url, dirname, filename).replace(" ", "%20"),
                    dir_name=DATAPATH,
                    save_name = filename,
                    store_directory=os.path.join(dataset_name, dirname),
                )
    else:
        for url, filenames in zip(dr["urls"], dr["files"]):
            for filename in filenames:
                _download_with_mirrors(
                    dr,
                    url=os.path.join(url, filename).replace(" ", "%20"),
                    dir_name=DATAPATH,
                    save_name = filename,
                    store_directory=dataset_name,
                )
    return True

def clear_cache(dataset_name=None):
    """Remove a data set from the cache"""
    dr = data_resources[dataset_name]
    if "dirs" in dr:
        for dirnames, filenames in zip(dr["dirs"], dr["files"]):
            for dirname, filename in zip(dirnames, filenames):
                path = os.path.join(DATAPATH, dataset_name, dirname, filename)
                if os.path.exists(path):
                    logging.info("clear_cache: removing " + path)
                    os.unlink(path)
            for dirname in dirnames:
                path = os.path.join(DATAPATH, dataset_name, dirname)
                if os.path.exists(path):
                    logging.info("clear_cache: remove directory " + path)
                    os.rmdir(path)

    else:
        for filenames in dr["files"]:
            for filename in filenames:
                path = os.path.join(DATAPATH, dataset_name, filename)
                if os.path.exists(path):
                    logging.info("clear_cache: remove " + path)
                    os.unlink(path)


def data_available(dataset_name=None):
    """Check if the data set is available on the local machine already."""
    dr = data_resources[dataset_name]
    if "dirs" in dr:
        for dirnames, filenames in zip(dr["dirs"], dr["files"]):
            for dirname, filename in zip(dirnames, filenames):
                if not os.path.exists(os.path.join(DATAPATH, dataset_name, dirname, filename)):
                    return False
    else:
        for filenames in dr["files"]:
            for filename in filenames:
                if not os.path.exists(os.path.join(DATAPATH, dataset_name, filename)):
                    return False
    return True


def authorize_download(dataset_name=None, prompt=prompt_stdin):
    """Check with the user that the are happy with terms and conditions for the data set."""
    print("Acquiring resource: " + dataset_name)
    # TODO, check resource is in dictionary!
    print("")
    dr = data_resources[dataset_name]
    print("Details of data: ")
    print(dr["details"])
    print("")
    if dr["citation"]:
        print("Please cite:")
        print(dr["citation"])
        print("")
    if dr["size"]:
        print(
            "After downloading the data will take up "
            + str(dr["size"])
            + " bytes of space."
        )
        print("")
    print("Data will be stored in " + os.path.join(DATAPATH, dataset_name) + ".")
    print("")
    if overide_manual_authorize:
        if dr["license"]:
            print("You have agreed to the following license:")
            print(dr["license"])
            print("")
        return True
    else:
        if dr["license"]:
            print("You must also agree to the following license:")
            print(dr["license"])
            print("")
        return prompt("Do you wish to proceed with the download? [yes/no]")

def pmlr_proceedings_list(data_set):
    """Open the proceedings list from a yaml file."""
    with open(os.path.join(DATAPATH, data_set, "proceedings.yaml"), "r") as f:
        try:
            proceedings = yaml.safe_load(f)
        except yaml.YAMLError as exc:
            print(exc)
            proceedings = {}
    return proceedings

def kepler_telescope_urls_files(datasets, messages=True):
    """
    Find which resources are missing on the local disk for the requested Kepler datasets.

    :param star_datasets: the star data sets to be checked for.
    :type star_datasets: tuple of lists containg kepler ids and data sets.
    """

    resource = data_resources["kepler_telescope_base"].copy()
    kepler_url = resource["urls"][0]

    resource["urls"] = []
    resource["files"] =  []

    dataset_dir = os.path.join(DATAPATH, "kepler_telescope")
    if not os.path.isdir(dataset_dir):
        os.makedirs(dataset_dir)
    for dataset in datasets:
        for kepler_id in datasets[dataset]: 
            file_name = "kplr" + kepler_id + "-" + dataset + "_llc.fits"
            cur_dataset_file = os.path.join(dataset_dir, file_name)
            if not os.path.exists(cur_dataset_file):
                file_download = [file_name]
                resource["files"].append(file_download)
                # datasets_mirror hosts a flat directory; STScI used nested paths.
                if "datasets_mirror" in kepler_url:
                    resource["urls"].append(kepler_url)
                else:
                    resource["urls"].append(
                        kepler_url + "/" + kepler_id[:4] + "/" + kepler_id + "/"
                    )
    return resource


def cmu_urls_files(subj_motions, messages=True):
    """
    Find which resources are missing on the local disk for the requested CMU motion capture motions.

    :param subj_motions: the subject motions to be checked for.
    :type subj_motions: tuple of lists containing subject numbers and motion numbers.
    """
    dr = data_resources["cmu_mocap_full"]
    cmu_url = dr["urls"][0]

    subjects_num = subj_motions[0]
    motions_num = subj_motions[1]

    resource = {"urls": [], "files": []}
    # Convert numbers to strings
    subjects = []
    motions = [list() for _ in range(len(subjects_num))]
    for i in range(len(subjects_num)):
        curSubj = str(int(subjects_num[i]))
        if int(subjects_num[i]) < 10:
            curSubj = "0" + curSubj
        subjects.append(curSubj)
        for j in range(len(motions_num[i])):
            curMot = str(int(motions_num[i][j]))
            if int(motions_num[i][j]) < 10:
                curMot = "0" + curMot
            motions[i].append(curMot)

    all_skels = []

    assert len(subjects) == len(motions)

    all_motions = []

    for i in range(len(subjects)):
        skel_dir = os.path.join(DATAPATH, "cmu_mocap")
        cur_skel_file = os.path.join(skel_dir, subjects[i] + ".asf")

        url_required = False
        file_download = []
        if not os.path.exists(cur_skel_file):
            # Current skel file doesn't exist.
            if not os.path.isdir(skel_dir):
                os.makedirs(skel_dir)
            # Add skel file to list.
            url_required = True
            file_download.append(subjects[i] + ".asf")
        for j in range(len(motions[i])):
            file_name = subjects[i] + "_" + motions[i][j] + ".amc"
            cur_motion_file = os.path.join(skel_dir, file_name)
            if not os.path.exists(cur_motion_file):
                url_required = True
                file_download.append(subjects[i] + "_" + motions[i][j] + ".amc")
        if url_required:
            resource["urls"].append(cmu_url + "/" + subjects[i] + "/")
            resource["files"].append(file_download)
    return resource
