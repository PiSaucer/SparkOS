# extended_paths.py
# Copyright (C) 2015 Kano Computing Ltd.
# License: http://www.gnu.org/licenses/gpl-2.0.txt GNU GPL v2
#
# Class to allow apps to access auxiliary files in non standard paths
import os
import logging
logger = logging.getLogger(__name__)


class MultiPathSearch:
    """ Maintains a list of paths where it should look for files or directories
    When a file, or directory is needed, it is possible to look into them and
    return the full, normalised path for this file
    """

    def __init__(self):
        self._paths = []

    @staticmethod
    def create(*args):
        """ Static method for creating a new instance of this Class. May be
        called with many paths as arguments. These will be added to the
        instance to be returned.
        :returns: An instance initialised with the paths provided
        :rtype: MultiPathSearch instance
        """
        inst = MultiPathSearch()
        inst.add_paths(args)
        return inst

    def get_paths(self):
        """ Return a list of paths in which the requested files and directories
        will be searched
        """
        return list(self._paths)

    @staticmethod
    def _normalise_path(path):
        return os.path.normpath(
                    os.path.realpath(
                        os.path.expanduser(path)))

    def add_path(self, path_name):
        """ Add a single path to the list of directories we will be looking
        into
        :param path_name: The path to be added as a string
        """
        if path_name:
            normalised = self._normalise_path(path_name)
            if normalised not in self._paths:
                self._paths.append(normalised)

    def remove_path(self, path_name):
        """ Remove a path from the list. If the path isn't included in the list
        do nothing
        :param path_name: Path to be removed from the list (as a string)
        """
        normalised = self._normalise_path(path_name)
        if normalised in self._paths:
            self._paths.remove(normalised)

    def add_paths(self, path_names):
        """ Add paths from iterable
        :param path_names: iterable with paths to be added (as strings)
        """
        for k in path_names:
            self.add_path(k)

    def remove_all_paths(self):
        self._paths.clear()

    def __apply_fun_to_dirs(self, function, file_name):
        fname_buf = file_name[:]
        if not os.path.isabs(fname_buf):
            # Maybe there are too many?,
            # TODO Conteplate changing this to a list
            dirs_check = (os.path.join(k, file_name)
                          for k in self._paths
                          if function(os.path.join(k, file_name)))
            try:
                fname_buf = next(dirs_check)
            except StopIteration:
                logger.error('{} not found in paths'.format(file_name))
                fname_buf = None
        else:
            if not function(fname_buf):
                return None
        return fname_buf

    # TODO Maybe add a decorator to cache results here ?
    def get_file(self, file_name):
        """ Provides the full path a file, if said file can be located in the
        internal list of paths
        :param file_name: file name whose full path will be returned
        :returns: None if the file is not found, full path to otherwise
        :rtype: str or None
        """
        return self.__apply_fun_to_dirs(os.path.isfile, file_name)

    def get_dir(self, dir_name):
        """ Provides the full path a directory, if said directory can be
        located in the internal list of paths
        :param dir_name: directory name whose full path will be returned
        :returns: None if the dir is not found, full path to otherwise
        :rtype: str or None
        """
        return self.__apply_fun_to_dirs(os.path.isdir, dir_name)


class AppDirHandle:
    def __init__(self):
        self._tasks = {}

    def register_path(self, task, path):
        """ Registers a path for a specific task
        :param task: Name of the task
        :param path: Path as a string
        """
        if task not in self._tasks:
            self._tasks[task] = MultiPathSearch.create(path)
        else:
            self._tasks[task].add_path(path)

    def unregister_path(self, task, path):
        """ Removes a path from a specific task
        :param task: Name of the task
        :param path: Path as a string
        """
        if task in self._tasks:
            self._tasks[task].remove_path(path)

    def unregister_all_paths(self, task):
        """ Remove all paths for a task
        :param task: Name of the task
        """
        if task in self._tasks:
            self._tasks[task].remove_all_paths()

    def unregister_task(self, task):
        """ Removes a whole task
        :param task: Name of the task
        """
        self._tasks.pop(task, None)

    def get_tasks(self):
        """ Get a list of available tasks
        :returns: A list of tasks
        :rtype: list
        """
        return list(self._tasks.keys())

    def get_task_paths(self, task):
        """ Get a list of the paths that are being used for a specific task
        :param task: Name of the task
        """
        ret_list = []
        if task not in self._tasks:
            return ret_list
        else:
            return self._tasks[task].get_paths()

    def get_file(self, task, path):
        """ Get the full path to the specified file in in the list.
        :param task: Name of the task
        :param path: File as a string
        :returns: A string of the full path to the file, None otherwise
        :rtype: str or None
        """
        if task not in self._tasks:
            logger.error("Task {} not registered, can't get file".format(task))
            return None
        else:
            ret = self._tasks[task].get_file(path)
            if not ret:
                logger.error(
                    "Couldn't find file {} in task {}".format(path, task))
            return ret

    def get_dir(self, task, path):
        """ Get the full path to the specified directory in in the list.
        :param task: Name of the task
        :param path: Directory as a string
        :returns: A string of the full path to the directory, None otherwise
        :rtype: str or None
        """
        if task not in self._tasks:
            logger.error("Task {} not registered, can't get dir".format(task))
            return None
        else:
            ret = self._tasks[task].get_dir(path)
            if not ret:
                logger.error(
                    "Couldn't find dir {} in task{}".format(path, task))
            return ret

content_dir = AppDirHandle()
