from setuptools import setup, find_packages

with open("requirements.txt") as f:
      install_requires = f.read().strip().split("\n")

setup(
      name="nuovopay_integration",
      version="1.0.0",
      description="NuovoPay Integration for ERPNext",
      author="KaydTech Solutions",
      author_email="info@kaydtechsolutions.com",
      packages=find_packages(),
      zip_safe=False,
      include_package_data=True,
      install_requires=install_requires,
)
