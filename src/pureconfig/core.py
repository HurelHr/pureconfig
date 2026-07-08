from typing import (
    Any,
    Optional,
    Callable,
    Type,
    TypeVar,
    dataclass_transform
)
from pathlib import Path
import sys
import os

T = TypeVar('T')

@dataclass_transform()
def configurate(providerFunc: 'Callable[[str], Any]') -> 'Callable[[Type[T]], Type[T]]':
    """
    fill values to decorated class

    Args:
        prividerFunc (Callable[[str], Any]): the function that recieves 1 str returns 1 object. this recieves 'field name' of class, returns proper value for that field.

    Returns:
        class: same class that decorated but values are filled.
    """

    def constructor(cls: 'Type[T]') -> 'Type[T]':
        annotations = getattr(cls, '__annotations__', {})

        for k, t in annotations.items():
            try:
                setattr(cls, k, t(providerFunc(k)))
            except ValueError as e:
                raise ValueError(f'un available value: {providerFunc(k)} to convert type: {t.__name__} for {k}.\noriginal messege: {e}')
            except TypeError as e:
                value = providerFunc(k)
                raise TypeError(f'un available type: {type(value)} value: {value} to convert type: {t.__name__} for {k}.\noriginal messege: {e}')

        return cls
    return constructor

class PlatformError(Exception):
    pass

def get_app_home(moduleName: 'Optional[str]' = None) -> 'Path':
    """
    returns app data path depends on your OS platform.

    Args:
        moduleName (str|None): the name of your module. if None, returns native home path, if name given, extend given name to home path

    Returns:
        Path: home path or home path/moduleName
    """
    # check flag for mobile platform
    mobile: 'bool' = False
    # distinguish OS platform
    match sys.platform:
        # windows platform
        case 'win32':
            appDataPath: 'Path' = Path(os.environ.get('LOCALAPPDATA', Path.home() / 'AppData' / "Local"))
        # macOS platform
        case 'darwin':
            appDataPath = Path.home() / 'Library' / 'Application Support'
        # Android platform
        case _ if sys.platform == 'android' or hasattr(sys, 'getandroidapilevel'):
            if 'PREFIX' in os.environ:
                appDataPath = Path(os.environ.get('XDG_CONFIG_HOME', Path.home()))
            else:
                fDirectory: 'Optional[str]' = os.environ.get('ANDROID_APP_PATH') or os.environ.get('FILES_DIR')
                appDataPath = Path(fDirectory) if fDirectory else Path('.')
            mobile = True
        # IOS platform
        case 'ios':
            appDataPath = Path.home() / 'Documents'
            mobile = True
        # Linux platform
        case 'linux':
            appDataPath = Path(os.environ.get('XDG_CONFIG_HOME', Path.home() / '.config'))
        # other platform
        case _:
            raise PlatformError('not supported platform for pureconfig.')

    # when module name given
    if moduleName:
        return appDataPath if mobile else (appDataPath / moduleName)
    # when module name is None
    return appDataPath